# Telegram TTS Bot (RU, бесплатно)

Бот для Telegram, который озвучивает русский текст бесплатными голосами.

## Что умеет

- Команда `/speak [svetlana|dmitry] <текст>`
- Команда `/voices` — список доступных голосов
- Если отправить обычное текстовое сообщение, бот озвучит его голосом `Svetlana`

## Технологии

- [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot)
- [edge-tts](https://github.com/rany2/edge-tts) — бесплатный нейро-TTS

## Быстрый старт

1. Установите зависимости:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Создайте Telegram-бота через [@BotFather](https://t.me/BotFather) и получите токен.

3. Настройте переменные окружения:

```bash
cp .env.example .env
# затем вставьте TELEGRAM_BOT_TOKEN в .env
```

4. Запустите бота:

```bash
python bot.py
```

## Команды

- `/start` — помощь
- `/voices` — список голосов
- `/speak svetlana Привет! Это тест.`
- `/speak dmitry Добрый день!`

## Примечания

- Проект использует бесплатный голосовой движок, поэтому стабильность/скорость могут зависеть от сети.
- Для длинных текстов лучше разбивать сообщение на части.
