# app.py
import argparse
import os
from datetime import datetime
from typing import List

from storage_pkg.models import HDD, SSD, Flash, StorageDevice
from storage_pkg.persistence import DatabaseManager, export_docx_report, export_xlsx_report


DEFAULT_DB = "data/storage_calculations.db"


def get_user_devices() -> List[StorageDevice]:
    """Позволяет пользователю ввести параметры устройств вручную."""
    devices = []
    print("\n=== Режим ручного ввода устройств хранения ===")
    print("Можно добавить несколько устройств (HDD, SSD, Flash).")
    print("Нажмите Enter без ввода типа, чтобы завершить.\n")

    while True:
        dtype = input("Тип устройства (HDD / SSD / Flash) или Enter для выхода: ").strip().lower()
        if not dtype:
            break

        if dtype not in ("hdd", "ssd", "flash"):
            print(" Неверный тип! Допустимо: HDD, SSD, Flash.")
            continue

        try:
            name = input("Имя устройства: ").strip() or dtype.upper()
            capacity = float(input("Ёмкость (GB): "))
            price = float(input("Цена (в рублях): "))
            read_speed = float(input("Скорость чтения (MB/s): "))
            write_speed = float(input("Скорость записи (MB/s): "))
            access_time = float(input("Время доступа (мс): "))
        except ValueError:
            print("⚠️  Ошибка ввода. Попробуйте снова.")
            continue

        if dtype == "hdd":
            device = HDD(name=name, capacity_gb=capacity, price=price,
                         read_speed_mb_s=read_speed, write_speed_mb_s=write_speed,
                         access_time_ms=access_time)
        elif dtype == "ssd":
            device = SSD(name=name, capacity_gb=capacity, price=price,
                         read_speed_mb_s=read_speed, write_speed_mb_s=write_speed,
                         access_time_ms=access_time)
        else:
            device = Flash(name=name, capacity_gb=capacity, price=price,
                           read_speed_mb_s=read_speed, write_speed_mb_s=write_speed,
                           access_time_ms=access_time)

        devices.append(device)
        print(f" Добавлено устройство: {device}\n")

    if not devices:
        print(" Не введено ни одного устройства — будут использованы стандартные примеры.\n")
        devices = sample_devices()

    return devices


def sample_devices() -> List[StorageDevice]:
    """Примеры устройств по умолчанию."""
    return [
        HDD(name="Seagate_2TB", capacity_gb=2000, price=60.0,
            read_speed_mb_s=160, write_speed_mb_s=150, access_time_ms=8),
        SSD(name="Samsung_1TB_NVMe", capacity_gb=1000, price=120.0,
            read_speed_mb_s=3500, write_speed_mb_s=3000, access_time_ms=0.03),
        Flash(name="Kingston_256GB", capacity_gb=256, price=25.0,
              read_speed_mb_s=400, write_speed_mb_s=150, access_time_ms=0.2),
    ]


def analyze(devices: List[StorageDevice], volume_gb: float, operation: str,
            db_path: str = DEFAULT_DB, export_dir: str = "reports"):
    """Основная логика анализа устройств и формирования отчётов."""
    os.makedirs(export_dir, exist_ok=True)
    db = DatabaseManager(db_path)
    devices_info = []

    for dev in devices:
        time_s = dev.read_time_seconds(volume_gb) if operation == "read" else dev.write_time_seconds(volume_gb)

        info = {
            "name": dev.name,
            "device_type": dev.__class__.__name__,
            "capacity_gb": dev.capacity_gb,
            "price": dev.price,
            "read_speed_mb_s": dev.read_speed_mb_s,
            "write_speed_mb_s": dev.write_speed_mb_s,
            "time_seconds": time_s,
            "price_per_gb": dev.price_per_gb(),
            "params_json": dev.to_dict()
        }
        devices_info.append(info)

        # Сохранение в БД
        record = {
            "timestamp": datetime.now().isoformat(sep=' ', timespec='seconds'),
            "device_type": info["device_type"],
            "name": info["name"],
            "params_json": info["params_json"],
            "volume_gb": volume_gb,
            "operation": operation,
            "time_seconds": time_s,
            "price_per_gb": info["price_per_gb"]
        }
        db.save_record(record)

    # Генерация отчётов
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    docx_path = os.path.join(export_dir, f"storage_report_{operation}_{timestamp}.docx")
    xlsx_path = os.path.join(export_dir, f"storage_report_{operation}_{timestamp}.xlsx")
    export_docx_report(devices_info, volume_gb, operation, docx_path)
    export_xlsx_report(devices_info, volume_gb, operation, xlsx_path)

    # Определяем лучшие устройства
    best_price = min(devices_info, key=lambda x: x['price_per_gb'])
    best_time = min(devices_info, key=lambda x: x['time_seconds'])

    return {
        "devices_info": devices_info,
        "best_price": best_price,
        "best_time": best_time,
        "docx_path": docx_path,
        "xlsx_path": xlsx_path
    }


def main():
    parser = argparse.ArgumentParser(description="Сравнение устройств хранения: расчёт времени чтения/записи и цены за ГБ.")
    parser.add_argument("--volume", "-v", type=float, default=10.0,
                        help="Объём данных в GB (по умолчанию 10)")
    parser.add_argument("--operation", "-o", choices=["read", "write"], default="read",
                        help="Тип операции: read или write")
    parser.add_argument("--interactive", "-i", action="store_true",
                        help="Включить ручной ввод параметров устройств")
    parser.add_argument("--db", type=str, default=DEFAULT_DB, help="Путь к SQLite БД")
    args = parser.parse_args()

    if args.interactive:
        devices = get_user_devices()
    else:
        devices = sample_devices()

    result = analyze(devices, args.volume, args.operation, db_path=args.db)

    print("\n РЕЗУЛЬТАТЫ СРАВНЕНИЯ")
    for d in result["devices_info"]:
        print(f"- {d['name']} ({d['device_type']}): время {d['time_seconds']:.3f} s, цена/GB {d['price_per_gb']:.4f}")

    print(f"\n Лучшее по цене/GB: {result['best_price']['name']} ({result['best_price']['price_per_gb']:.4f})")
    print(f" Лучшее по скорости ({args.operation}): {result['best_time']['name']} ({result['best_time']['time_seconds']:.3f} s)")

    print(f"\n Отчёты сохранены:\n- DOCX: {result['docx_path']}\n- XLSX: {result['xlsx_path']}")
    print(f"  База данных: {args.db}")


if __name__ == "__main__":
    main()
