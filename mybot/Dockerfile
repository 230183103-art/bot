FROM python:3.11-slim

# Устанавливаем рабочую директорию
WORKDIR /mybot

# Копируем зависимости
COPY requirements.txt /mybot/

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем проект (кроме того, что в .dockerignore)
COPY . /mybot/

# Запускаем сервер Flask + бота
CMD ["python", "bot.py"]
