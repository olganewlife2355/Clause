# Telegram Content Parser

Парсер контенту з Telegram каналів. Збирає повідомлення, метадані (перегляди, репости, медіа) та експортує у JSON або CSV.

## Встановлення

```bash
# Створіть віртуальне середовище
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# Встановіть залежності
pip install -r requirements.txt
```

## Налаштування

1. Отримайте API ключі на [my.telegram.org/apps](https://my.telegram.org/apps)
2. Скопіюйте `.env.example` у `.env` та заповніть дані:

```bash
cp .env.example .env
```

```env
TELEGRAM_API_ID=12345678
TELEGRAM_API_HASH=your_api_hash_here
CHANNELS=@channel1,@channel2
```

## Використання

```bash
# Парсинг каналів з .env
python main.py

# Парсинг конкретних каналів
python main.py @ukraine_news @techua

# З лімітом повідомлень
python main.py @channel --limit 50

# Експорт у CSV
python main.py @channel --format csv

# Вказати директорію для збереження
python main.py @channel --output results/
```

## Структура проекту

```
├── main.py              # Точка входу (CLI)
├── src/
│   ├── parser.py        # Парсинг Telegram каналів
│   └── exporter.py      # Експорт у JSON/CSV
├── data/                # Результати парсингу
├── .env.example         # Шаблон конфігурації
├── requirements.txt     # Залежності
└── README.md
```

## Формат даних

Кожне повідомлення містить:

| Поле | Опис |
|------|------|
| `id` | ID повідомлення |
| `channel` | Username каналу |
| `channel_title` | Назва каналу |
| `date` | Дата публікації |
| `text` | Текст повідомлення |
| `views` | Кількість переглядів |
| `forwards` | Кількість репостів |
| `media_type` | Тип медіа (photo/document/webpage) |
| `url` | Пряме посилання на повідомлення |
