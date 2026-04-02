"""
Telegram Content Parser — парсер контенту з Telegram каналів.

Використання:
    python main.py                  — парсинг каналів з .env файлу
    python main.py @channel1 @channel2  — парсинг вказаних каналів
    python main.py --limit 50      — обмеження кількості повідомлень
    python main.py --format csv    — експорт у CSV формат
"""

import argparse
import asyncio
import os
import sys

from dotenv import load_dotenv

from src.exporter import ContentExporter
from src.parser import TelegramParser


def parse_args():
    parser = argparse.ArgumentParser(
        description="Парсер контенту з Telegram каналів"
    )
    parser.add_argument(
        "channels",
        nargs="*",
        help="Список каналів для парсингу (наприклад: @channel1 @channel2)",
    )
    parser.add_argument(
        "--limit", "-l",
        type=int,
        default=None,
        help="Кількість повідомлень на канал (за замовчуванням з .env або 100)",
    )
    parser.add_argument(
        "--format", "-f",
        choices=["json", "csv"],
        default=None,
        help="Формат експорту (за замовчуванням з .env або json)",
    )
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="Директорія для збереження (за замовчуванням з .env або data/)",
    )
    return parser.parse_args()


async def main():
    load_dotenv()

    args = parse_args()

    api_id = os.getenv("TELEGRAM_API_ID")
    api_hash = os.getenv("TELEGRAM_API_HASH")

    if not api_id or not api_hash:
        print("Помилка: встановіть TELEGRAM_API_ID та TELEGRAM_API_HASH")
        print("Скопіюйте .env.example у .env та заповніть свої дані:")
        print("  cp .env.example .env")
        print("Отримати API ключі: https://my.telegram.org/apps")
        sys.exit(1)

    # Визначення каналів
    channels = args.channels
    if not channels:
        env_channels = os.getenv("CHANNELS", "")
        channels = [ch.strip() for ch in env_channels.split(",") if ch.strip()]

    if not channels:
        print("Помилка: вкажіть канали для парсингу.")
        print("Через аргументи:  python main.py @channel1 @channel2")
        print("Або в .env файлі: CHANNELS=@channel1,@channel2")
        sys.exit(1)

    limit = args.limit or int(os.getenv("MESSAGE_LIMIT", "100"))
    export_format = args.format or os.getenv("EXPORT_FORMAT", "json")
    output_dir = args.output or os.getenv("OUTPUT_DIR", "data")

    # Парсинг
    parser = TelegramParser(int(api_id), api_hash)
    exporter = ContentExporter(output_dir)

    try:
        await parser.connect()

        print(f"\nКанали для парсингу: {', '.join(channels)}")
        print(f"Ліміт повідомлень: {limit}")
        print(f"Формат експорту: {export_format}\n")

        messages = await parser.parse_multiple_channels(channels, limit)

        if messages:
            filepath = exporter.export(messages, export_format)
            print(f"\nГотово! Результат збережено у: {filepath}")
            print(f"Всього повідомлень: {len(messages)}")
        else:
            print("\nНе знайдено повідомлень для збереження.")
    finally:
        await parser.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
