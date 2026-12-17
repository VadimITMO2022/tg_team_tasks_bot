import os
from dotenv import load_dotenv

# Загружаем переменные окружения из файла .env
load_dotenv()

# Получаем токен бота; если его нет, вызываем понятную ошибку
BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("Не найден BOT_TOKEN! Проверьте файл .env")

# Имя файла локальной базы данных SQLite
DB_NAME = "tasks.db"
