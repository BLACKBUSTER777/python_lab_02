# storage_pkg/persistence.py
import sqlite3
import json
import os
from datetime import datetime
from typing import Dict, Any, List

from docx import Document
from docx.shared import Pt
from openpyxl import Workbook

DB_PATH_DEFAULT = os.path.join("data", "storage_calculations.db")


class DatabaseManager:
    def __init__(self, db_path: str = DB_PATH_DEFAULT):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = db_path
        self._ensure_table()

    def __del__(self):
        try:
            self.conn.close()
        except Exception:
            pass
        
    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _ensure_table(self):
        with self._connect() as conn:
            conn.execute("""
            CREATE TABLE IF NOT EXISTS calculations (
                id INTEGER PRIMARY KEY,
                timestamp TEXT,
                device_type TEXT,
                name TEXT,
                params_json TEXT,
                volume_gb REAL,
                operation TEXT,
                time_seconds REAL,
                price_per_gb REAL
            );
            """)
            conn.commit()

    def save_record(self, record: Dict[str, Any]):
        """
        record fields:
          timestamp, device_type, name, params_json, volume_gb, operation, time_seconds, price_per_gb
        """
        with self._connect() as conn:
            conn.execute("""
                INSERT INTO calculations (timestamp, device_type, name, params_json, volume_gb, operation, time_seconds, price_per_gb)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                record.get("timestamp"),
                record.get("device_type"),
                record.get("name"),
                json.dumps(record.get("params_json", {})),
                record.get("volume_gb"),
                record.get("operation"),
                record.get("time_seconds"),
                record.get("price_per_gb")
            ))
            conn.commit()

    def fetch_all(self) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            cur = conn.execute("SELECT id, timestamp, device_type, name, params_json, volume_gb, operation, time_seconds, price_per_gb FROM calculations")
            rows = cur.fetchall()
        return [
            {
                "id": r[0],
                "timestamp": r[1],
                "device_type": r[2],
                "name": r[3],
                "params": json.loads(r[4]) if r[4] else {},
                "volume_gb": r[5],
                "operation": r[6],
                "time_seconds": r[7],
                "price_per_gb": r[8]
            } for r in rows
        ]
    



def export_docx_report(devices_info: list, volume_gb: float, operation: str, out_path: str):
    """
    devices_info: list of dicts with keys: name, device_type, capacity_gb, price, read_speed_mb_s, write_speed_mb_s, time_seconds, price_per_gb
    """
    doc = Document()
    doc.styles['Normal'].font.name = 'Arial'
    doc.styles['Normal'].font.size = Pt(11)

    doc.add_heading('Отчёт: сравнение устройств хранения', level=1)
    doc.add_paragraph(f"Дата: {datetime.now().isoformat(sep=' ', timespec='seconds')}")
    doc.add_paragraph(f"Операция: {operation.capitalize()} {volume_gb} GB")
    doc.add_paragraph("")

    table = doc.add_table(rows=1, cols=8)
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = "Имя"
    hdr_cells[1].text = "Тип"
    hdr_cells[2].text = "Ёмкость (GB)"
    hdr_cells[3].text = "Цена"
    hdr_cells[4].text = "Скор. чтения (MB/s)"
    hdr_cells[5].text = "Скор. записи (MB/s)"
    hdr_cells[6].text = "Время (s)"
    hdr_cells[7].text = "Цена/GB"

    for d in devices_info:
        row = table.add_row().cells
        row[0].text = str(d.get("name"))
        row[1].text = str(d.get("device_type"))
        row[2].text = f"{d.get('capacity_gb')}"
        row[3].text = f"{d.get('price')}"
        row[4].text = f"{d.get('read_speed_mb_s')}"
        row[5].text = f"{d.get('write_speed_mb_s')}"
        row[6].text = f"{d.get('time_seconds'):.3f}"
        row[7].text = f"{d.get('price_per_gb'):.4f}"

    # финал: лучшая по цене за GB и лучшая по скорости
    best_price = min(devices_info, key=lambda x: x['price_per_gb'])
    best_speed = min(devices_info, key=lambda x: x['time_seconds'])
    doc.add_paragraph("")
    doc.add_paragraph(f"Лучшее по цене/GB: {best_price['name']} ({best_price['price_per_gb']:.4f})")
    doc.add_paragraph(f"Лучшее по времени операции: {best_speed['name']} ({best_speed['time_seconds']:.3f} s)")

    doc.save(out_path)
    return out_path


def export_xlsx_report(devices_info: list, volume_gb: float, operation: str, out_path: str):
    wb = Workbook()
    ws = wb.active
    ws.title = "Сравнение устройств"
    headers = ["Имя", "Тип", "Ёмкость (GB)", "Цена", "Чтение MB/s", "Запись MB/s", "Время s", "Цена/GB"]
    ws.append(headers)
    for d in devices_info:
        ws.append([
            d.get("name"),
            d.get("device_type"),
            d.get("capacity_gb"),
            d.get("price"),
            d.get("read_speed_mb_s"),
            d.get("write_speed_mb_s"),
            round(d.get("time_seconds"), 6),
            round(d.get("price_per_gb"), 6)
        ])

    # метаданные
    meta = wb.create_sheet("Meta")
    meta.append(["Дата", datetime.now().isoformat(sep=' ', timespec='seconds')])
    meta.append(["Операция", operation])
    meta.append(["Объём GB", volume_gb])

    wb.save(out_path)
    return out_path
