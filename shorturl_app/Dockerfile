# Версия Python
FROM python:3.11-slim

# Рабочая папка внутри контейнера
WORKDIR /app

# Файл с зависимостями
COPY requirements.txt .
# Команда для запуска установки
RUN pip install --no-cache-dir -r requirements.txt

# Исходный код приложения
COPY main.py .

# Cоздание директории /app/data внутри образа на этапе сборки (если запуск не от root)
RUN mkdir -p /app/data
# Объявление точки монтирования
VOLUME /app/data

# Порт
EXPOSE 80

# Команда для запуска
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "80"]