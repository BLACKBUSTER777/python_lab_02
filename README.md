# python_lab_02# Storage Performance Project

Простой инструмент для оценки времени чтения/записи заданного объёма данных для трёх типов устройств хранения: HDD, SSD, Flash. 
Также вычисляет наиболее выгодное устройство по критерию цена за ГБ.

## Структура
- `storage_pkg/` — пакет с тремя модулями: `models.py`, `utils.py`, `persistence.py`.
- `app.py` — CLI.
- `data/` — здесь хранится sqlite БД (создаётся автоматически).
- `reports/` — отчёты (.docx и .xlsx) создаются здесь.

## Установка
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate     # Windows
pip install -r requirements.txt
python app.py --volume 10 --operation read
python app.py --interactive
sqlite3 data/storage_calculations.db
docker build --platform linux/amd64 -t myapp . #Собрать образ
docker run --rm -it storage-app
docker run --rm -it -v "%cd%\reports:/app/reports" -v "%cd%\data:/app/data" storage-app
pytest -v
python -m pytest -v
```
