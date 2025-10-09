# Используем официальный образ Python
FROM python:3.11-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем все файлы проекта в контейнер
COPY . .

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Создаём папки для отчётов и базы
RUN mkdir -p data reports

# Указываем команду запуска по умолчанию
CMD ["python", "app.py", "--volume", "10", "--operation", "read"]
