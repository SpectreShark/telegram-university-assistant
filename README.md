# Telegram University Assistant

Telegram-бот для поиска информации о вузах и мероприятиях с сохранением избранного в SQLite.

## Возможности

- просмотр мероприятий по категориям;
- карточки вузов и событий;
- добавление и удаление избранного;
- парсинг проходных баллов и олимпиад;
- хранение данных в SQLite.

## Технологии

Python, pyTelegramBotAPI, SQLite, Requests, Beautiful Soup, dataclasses.

## Структура

```text
bot.py                          Telegram-интерфейс и обработчики
database.py                     модели, схема и запросы SQLite
parser_olimp_univ.py            парсер олимпиад
parser_universitites_ballov.py  парсер проходных баллов
```

## Запуск

```bash
pip install pyTelegramBotAPI requests beautifulsoup4
```

Скопируйте `.env.example` в `.env`, задайте `TELEGRAM_BOT_TOKEN` и выполните:

```bash
python bot.py
```
