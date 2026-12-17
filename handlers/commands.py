from datetime import datetime
from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, Message

from config import DB_NAME
from database.db import Database

# Создаём роутер для привязки обработчиков команд
router = Router()

# Инициализируем объект базы данных
db = Database(DB_NAME)


class AddTaskState(StatesGroup):
    """Состояния для сценария добавления новой задачи."""
    waiting_for_text = State()


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    """Обработчик команды /start: приветствует пользователя и выводит список команд."""
    welcome_text = (
        "Привет! Я бот для сбора и хранения задач команды.\n\n"
        "Доступные команды:\n"
        "/start — показать это сообщение\n"
        "/add — добавить новую задачу\n"
        "/list — показать список всех задач\n"
        "/list_csv — скачать список задач в формате CSV"
    )
    await message.answer(welcome_text)


@router.message(Command("add"))
async def cmd_add(message: Message, state: FSMContext) -> None:
    """Обработчик команды /add: переводит бота в режим ожидания текста задачи."""
    await state.set_state(AddTaskState.waiting_for_text)
    await message.answer("Введите текст новой задачи:")


@router.message(AddTaskState.waiting_for_text)
async def process_task_text(message: Message, state: FSMContext) -> None:
    """Принимает текст задачи от пользователя, сохраняет в БД и сбрасывает состояние."""
    if not message.text:
        await message.answer("Пожалуйста, отправьте задачу обычным текстовым сообщением.")
        return

    # Определяем имя автора (username или имя профиля)
    author = f"@{message.from_user.username}" if message.from_user.username else message.from_user.full_name

    # Сохраняем задачу в SQLite
    db.add_task(text=message.text, user=author)

    # Завершаем состояние ожидания
    await state.clear()
    await message.answer(f"Задача успешно сохранена!\nТекст: {message.text}\nАвтор: {author}")


@router.message(Command("list"))
async def cmd_list(message: Message) -> None:
    """Обработчик команды /list: выводит все сохранённые задачи в порядке добавления."""
    tasks = db.get_all_tasks()

    if not tasks:
        await message.answer("Список задач пока пуст. Добавьте первую через /add.")
        return

    lines = ["Список всех задач команды:\n"]
    for task_id, text, user, created_at in tasks:
        lines.append(f"#{task_id} | {text}\nАвтор: {user} | Дата: {created_at}\n")

    await message.answer("\n".join(lines))


@router.message(Command("list_csv"))
async def cmd_list_csv(message: Message) -> None:
    """Обработчик команды /list_csv: формирует CSV-файл и отправляет его в чат."""
    tasks = db.get_all_tasks()

    if not tasks:
        await message.answer("Нечего выгружать — список задач пуст.")
        return

    # Получаем готовые байты CSV-файла
    csv_bytes = db.export_to_csv()

    # Формируем имя файла с текущей датой и временем
    filename = f"tasks_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    # Оборачиваем байты в BufferedInputFile (стандарт aiogram 3.x)
    document = BufferedInputFile(file=csv_bytes, filename=filename)

    await message.answer_document(
        document=document,
        caption=f"Выгрузка задач в формате CSV (всего записей: {len(tasks)})."
    )
