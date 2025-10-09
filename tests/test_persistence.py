# tests/test_persistence.py
import os
import tempfile
from storage_pkg.persistence import DatabaseManager, export_docx_report, export_xlsx_report


# def test_database_save_and_fetch():
#     fd, db_path = tempfile.mkstemp(suffix=".db")
#     os.close(fd)
#     db = DatabaseManager(db_path)

#     record = {
#         "timestamp": "2025-10-08 00:00:00",
#         "device_type": "SSD",
#         "name": "TestSSD",
#         "params_json": {"capacity_gb": 500},
#         "volume_gb": 10,
#         "operation": "read",
#         "time_seconds": 2.5,
#         "price_per_gb": 0.1
#     }
#     db.save_record(record)
#     rows = db.fetch_all()
#     assert len(rows) >= 1
#     assert "SSD" in rows[0]["device_type"]
#     os.remove(db_path)


def test_export_docx_and_xlsx(tmp_path):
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

    docx_path = tmp_path / "report.docx"
    xlsx_path = tmp_path / "report.xlsx"

    export_docx_report(devices_info, 10, "read", str(docx_path))
    export_xlsx_report(devices_info, 10, "read", str(xlsx_path))

    assert docx_path.exists()
    assert xlsx_path.exists()
