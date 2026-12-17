import csv
import io
import sqlite3
from datetime import datetime, timezone, timedelta


class Database:
    """Класс для управления базой данных SQLite3."""

    def __init__(self, db_name: str):
        """Сохраняет имя файла БД и создаёт таблицу при запуске."""
        self.db_name = db_name
        self.create_table()

    def _get_connection(self) -> sqlite3.Connection:
        """Создаёт и возвращает соединение с базой данных."""
        return sqlite3.connect(self.db_name)

    def create_table(self) -> None:
        """Создаёт таблицу tasks, если она ещё не существует."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL,
                    user TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def add_task(self, text: str, user: str) -> None:
        """Добавляет новую задачу в таблицу tasks с текущим временем (МСК)."""
        msk_tz = timezone(timedelta(hours=3))
        created_at = datetime.now(msk_tz).strftime("%Y-%m-%d %H:%M:%S")

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO tasks (text, user, created_at) VALUES (?, ?, ?)",
                (text, user, created_at),
            )
            conn.commit()

    def get_all_tasks(self) -> list[tuple]:
        """Возвращает список всех задач в порядке их добавления (по возрастанию id)."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, text, user, created_at FROM tasks ORDER BY id ASC")
            return cursor.fetchall()

    def export_to_csv(self) -> bytes:
        """Формирует CSV-файл в памяти (в кодировке UTF-8 с BOM для Excel) и возвращает байты."""
        tasks = self.get_all_tasks()

        # Используем строковый буфер для записи CSV
        output = io.StringIO()
        # Точка с запятой (;) — стандартный разделитель для русскоязычного Excel
        writer = csv.writer(output, delimiter=";")

        # Записываем заголовки колонок
        writer.writerow(["ID", "Текст задачи", "Автор", "Дата создания"])

        # Записываем все строки задач из базы данных
        for task in tasks:
            writer.writerow(task)

        # Кодируем в utf-8-sig, чтобы кириллица корректно открывалась в Excel и LibreOffice
        return output.getvalue().encode("utf-8-sig")
