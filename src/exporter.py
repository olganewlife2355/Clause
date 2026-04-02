"""Модуль для експорту зібраного контенту у різні формати."""

import csv
import json
import os
from datetime import datetime


class ContentExporter:
    """Експортер контенту у JSON та CSV формати."""

    def __init__(self, output_dir: str = "data"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def _generate_filename(self, prefix: str, ext: str) -> str:
        """Згенерувати ім'я файлу з часовою міткою."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return os.path.join(self.output_dir, f"{prefix}_{timestamp}.{ext}")

    def export_json(self, messages: list[dict], filename: str | None = None) -> str:
        """
        Експорт повідомлень у JSON.

        Args:
            messages: Список повідомлень
            filename: Ім'я файлу (опціонально)

        Returns:
            Шлях до створеного файлу
        """
        if filename is None:
            filename = self._generate_filename("telegram_content", "json")

        output = {
            "exported_at": datetime.now().isoformat(),
            "total_messages": len(messages),
            "messages": messages,
        }

        with open(filename, "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)

        print(f"Експортовано {len(messages)} повідомлень у {filename}")
        return filename

    def export_csv(self, messages: list[dict], filename: str | None = None) -> str:
        """
        Експорт повідомлень у CSV.

        Args:
            messages: Список повідомлень
            filename: Ім'я файлу (опціонально)

        Returns:
            Шлях до створеного файлу
        """
        if filename is None:
            filename = self._generate_filename("telegram_content", "csv")

        if not messages:
            print("Немає повідомлень для експорту.")
            return filename

        fieldnames = [
            "id", "channel", "channel_title", "date", "text",
            "views", "forwards", "media_type", "has_media", "url", "parsed_at",
        ]

        with open(filename, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for msg in messages:
                writer.writerow({k: msg.get(k, "") for k in fieldnames})

        print(f"Експортовано {len(messages)} повідомлень у {filename}")
        return filename

    def export(self, messages: list[dict], fmt: str = "json") -> str:
        """Експорт у вказаний формат."""
        if fmt == "csv":
            return self.export_csv(messages)
        return self.export_json(messages)
