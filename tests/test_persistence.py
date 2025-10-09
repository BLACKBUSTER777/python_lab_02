# tests/test_persistence.py
import os
import tempfile
from storage_pkg.persistence import DatabaseManager, export_docx_report, export_xlsx_report

# Проверяем экспорт отчётов DOCX и XLSX
def test_export_docx_and_xlsx(tmp_path):
    # подготавливаем тестовые данные об устройствах
    devices_info = [
        {
            "name": "TestDrive",
            "device_type": "SSD",
            "capacity_gb": 1000,
            "price": 100,
            "read_speed_mb_s": 3500,
            "write_speed_mb_s": 3000,
            "time_seconds": 2.5,
            "price_per_gb": 0.1
        }
    ]

    # пути для временных отчётов
    docx_path = tmp_path / "report.docx"
    xlsx_path = tmp_path / "report.xlsx"

    # создаём отчёты через функции из persistence.py
    export_docx_report(devices_info, 10, "read", str(docx_path))
    export_xlsx_report(devices_info, 10, "read", str(xlsx_path))

    # проверяем, что файлы реально создались
    assert docx_path.exists()
    assert xlsx_path.exists()
