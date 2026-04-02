"""Модуль для парсингу контенту з Telegram каналів."""

import asyncio
import os
from datetime import datetime

from telethon import TelegramClient
from telethon.tl.types import (
    MessageMediaDocument,
    MessageMediaPhoto,
    MessageMediaWebPage,
)


class TelegramParser:
    """Парсер контенту з Telegram каналів."""

    def __init__(self, api_id: int, api_hash: str, session_name: str = "parser_session"):
        self.api_id = api_id
        self.api_hash = api_hash
        self.session_name = session_name
        self.client = TelegramClient(self.session_name, self.api_id, self.api_hash)

    async def connect(self):
        """Підключення до Telegram API."""
        await self.client.start()
        me = await self.client.get_me()
        print(f"Авторизовано як: {me.first_name} (ID: {me.id})")

    async def disconnect(self):
        """Відключення від Telegram API."""
        await self.client.disconnect()

    async def get_channel_info(self, channel: str) -> dict:
        """Отримати інформацію про канал."""
        entity = await self.client.get_entity(channel)
        return {
            "id": entity.id,
            "title": getattr(entity, "title", None),
            "username": getattr(entity, "username", None),
            "participants_count": getattr(entity, "participants_count", None),
        }

    async def parse_channel(self, channel: str, limit: int = 100) -> list[dict]:
        """
        Парсинг повідомлень з каналу.

        Args:
            channel: Username або посилання на канал (@channel або https://t.me/channel)
            limit: Кількість повідомлень для парсингу

        Returns:
            Список повідомлень у вигляді словників
        """
        messages = []
        entity = await self.client.get_entity(channel)
        channel_title = getattr(entity, "title", channel)

        print(f"Парсинг каналу: {channel_title} (ліміт: {limit})...")

        async for message in self.client.iter_messages(entity, limit=limit):
            msg_data = self._extract_message_data(message, channel_title, channel)
            if msg_data:
                messages.append(msg_data)

        print(f"  Зібрано {len(messages)} повідомлень з {channel_title}")
        return messages

    def _extract_message_data(self, message, channel_title: str, channel: str) -> dict | None:
        """Витягнути дані з повідомлення."""
        if message.message is None and message.media is None:
            return None

        media_type = self._get_media_type(message.media)

        return {
            "id": message.id,
            "channel": channel,
            "channel_title": channel_title,
            "date": message.date.isoformat() if message.date else None,
            "text": message.message or "",
            "views": message.views or 0,
            "forwards": message.forwards or 0,
            "media_type": media_type,
            "has_media": message.media is not None,
            "url": f"https://t.me/{channel.lstrip('@')}/{message.id}",
            "parsed_at": datetime.now().isoformat(),
        }

    @staticmethod
    def _get_media_type(media) -> str | None:
        """Визначити тип медіа у повідомленні."""
        if media is None:
            return None
        if isinstance(media, MessageMediaPhoto):
            return "photo"
        if isinstance(media, MessageMediaDocument):
            return "document"
        if isinstance(media, MessageMediaWebPage):
            return "webpage"
        return "other"

    async def parse_multiple_channels(
        self, channels: list[str], limit: int = 100
    ) -> list[dict]:
        """
        Парсинг кількох каналів.

        Args:
            channels: Список каналів
            limit: Ліміт повідомлень на кожен канал

        Returns:
            Об'єднаний список повідомлень з усіх каналів
        """
        all_messages = []
        for channel in channels:
            try:
                messages = await self.parse_channel(channel.strip(), limit)
                all_messages.extend(messages)
            except Exception as e:
                print(f"Помилка при парсингу {channel}: {e}")
        return all_messages
