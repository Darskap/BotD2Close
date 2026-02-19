# Dota 2 Match Bot

Discord бот для управления in-house матчами Dota 2 в русскоязычном сообществе.

## Возможности

- **Управление матчами**: Создание, запуск, отмена и завершение матчей
- **Система регистрации**: Регистрация игроков с выбором роли (Carry, Mid, Offlane, Support, Hard Support)
- **Два режима игры**: Случайное распределение команд или режим капитанов
- **Автоматическое создание каналов**: При запуске матча создаются категория, текстовые и голосовые каналы для команд
- **Система статистики**: Отслеживание игр, побед, поражений и винрейта игроков
- **Таблица лидеров**: Рейтинг игроков по победам или винрейту
- **Система банов**: Временные и постоянные баны для нарушителей
- **Восстановление после перезагрузки**: Бот восстанавливает активные матчи после перезагрузки

## Требования

- Python 3.11+
- Discord бот токен
- Библиотека `disnake`

## Установка

1. Клонируйте репозиторий:
```bash
git clone <repo_url>
cd DiscordBot
```

2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. Настройте `config.json`:
```json
{
  "token": "YOUR_BOT_TOKEN",
  "bot_name": "YourBotName"
}
```

4. Запустите бота:
```bash
python -m bot.main
```

## Конфигурация

### config.json

| Параметр | Описание |
|----------|----------|
| `token` | Токен Discord бота |
| `bot_name` | Имя бота |
| `prefix` | Префикс команд (по умолчанию `!`) |
| `database_url` | URL базы данных (по умолчанию `sqlite:///bot.db`) |
| `max_players` | Максимум игроков в матче (по умолчанию 10) |
| `min_matches_for_stats` | Минимум матчей для таблицы лидеров (по умолчанию 5) |

### Настройка ролей и каналов

Добавьте в `config.json` ID ролей и каналов:

```json
{
  "roles": {
    "host": "ROLE_ID",
    "player": "ROLE_ID",
    "banned": "ROLE_ID"
  },
  "channels": {
    "registration": "CHANNEL_ID",
    "match_logs": "CHANNEL_ID"
  }
}
```

## Команды

### Управление матчами

| Команда | Описание |
|---------|----------|
| `/create_match` | Создать новый матч |
| `/matches` | Показать список активных матчей |
| `/match [id]` | Показать информацию о матче |
| `/start_match [id]` | Начать матч (только хост) |
| `/cancel_match [id]` | Отменить матч (только хост) |
| `/finish_match [id] [winner]` | Завершить матч (только хост) |
| `/distribute_teams [id]` | Распределить команды случайно |

### Регистрация

| Команда | Описание |
|---------|----------|
| `/register [match_id] [role]` | Зарегистрироваться в матче |
| `/unregister [match_id]` | Отменить регистрацию |

### Статистика

| Команда | Описание |
|---------|----------|
| `/profile [user]` | Показать профиль игрока |
| `/leaderboard [sort]` | Показать таблицу лидеров |

### Баны

| Команда | Описание |
|---------|----------|
| `/ban [user] [type] [reason]` | Забанить игрока |
| `/unban [user]` | Разбанить игрока |
| `/bans` | Показать список банов |

## Роли Dota 2

- **Carry** (Керри) 🎯
- **Mid** (Мидер) ⚔️
- **Offlane** (Оффлейн) 🛡️
- **Support** (Саппорт) ❤️
- **Hard Support** (Хардсаппорт) 💙

## Структура проекта

```
bot/
├── main.py              # Главный файл бота
├── config.py            # Конфигурация
├── database/
│   ├── __init__.py
│   └── models.py        # Модели базы данных
├── services/
│   ├── __init__.py
│   ├── match_service.py      # Управление матчами
│   ├── registration_service.py # Регистрация
│   ├── team_service.py       # Команды
│   ├── stats_service.py     # Статистика
│   └── ban_service.py       # Баны
├── ui/
│   ├── __init__.py
│   ├── buttons.py      # Кнопки
│   ├── selects.py      # Select меню
│   └── panels.py       # Embed панели
└── utils/
    ├── __init__.py
    ├── generators.py   # Генераторы данных
    └── permissions.py  # Проверка прав
```

## Развёртывание на Linux VPS

1. Установите Python 3.11+:
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

2. Создайте виртуальное окружение:
```bash
python3 -m venv venv
source venv/bin/activate
```

3. Установите зависимости:
```bash
pip install -r requirements.txt
```

4. Настройте systemd сервис:
```bash
sudo nano /etc/systemd/system/dota-bot.service
```

Содержание:
```ini
[Unit]
Description=Dota 2 Match Bot
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/DiscordBot
ExecStart=/home/ubuntu/DiscordBot/venv/bin/python -m bot.main
Restart=always

[Install]
WantedBy=multi-user.target
```

5. Запустите бота:
```bash
sudo systemctl enable dota-bot
sudo systemctl start dota-bot
```

## Лицензия

MIT License
