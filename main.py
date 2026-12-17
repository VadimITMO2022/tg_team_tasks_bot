import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from handlers.commands import router


async def main() -> None:
    """Главная асинхронная функция инициализации и запуска бота."""
    # Настраиваем вывод логов в консоль для отслеживания работы
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    # Создаём экземпляры бота и диспетчера с хранилищем состояний в памяти
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    # Подключаем роутер с обработчиками команд
    dp.include_router(router)

    # Удаляем старые вебхуки/накопленные сообщения и запускаем поллинг
    await bot.delete_webhook(drop_pending_updates=True)
    logging.info("Бот успешно запущен и готов к работе!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("Работа бота остановлена пользователем.")
