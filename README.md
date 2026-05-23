# 100 дней желаний — Telegram-бот

Мотивационный чат-бот на **Python** и **aiogram 3**: помогает 100 дней (или до достижения цели) ежедневно фиксировать шаги к мечте.

## Возможности

- При `/start` — подробное описание цели и ощущений при её достижении
- Каждый день — сообщение «День N» и вопрос: *Что сегодня сделано для достижения цели?*
- Умная реакция на ответ (похвала или честный «нулевой» день)
- С 5-го дня — кнопки **«Цель достигнута!!!»** и **«Отказаться от цели»**
- Заготовка под подключение ИИ-советника (`bot/services/ai_provider.py`)

## Быстрый старт

1. Создайте бота у [@BotFather](https://t.me/BotFather) и скопируйте токен.

2. Установите зависимости:

```bash
pip install -r requirements.txt
```

3. Скопируйте настройки:

```bash
copy .env.example .env
```

Отредактируйте `.env` — укажите `BOT_TOKEN`.

4. Запуск:

```bash
python main.py
```

## Настройки (.env)

| Переменная | Описание |
|------------|----------|
| `BOT_TOKEN` | Токен Telegram-бота |
| `TIMEZONE` | Часовой пояс для напоминаний (например `Europe/Moscow`) |
| `DAILY_HOUR` / `DAILY_MINUTE` | Время ежедневного вопроса |
| `PROXY_URL` | Прокси, если `api.telegram.org` недоступен (VPN/Clash/V2Ray) |
| `AI_PROVIDER` | `openai` — когда подключите ИИ |

## Ошибка «Cannot connect to api.telegram.org»

С вашей сети сервер Telegram API может быть **заблокирован или недоступен**. Проверка в PowerShell:

```powershell
Test-NetConnection api.telegram.org -Port 443
```

Если `TcpTestSucceeded : False`:

1. Включите **VPN**, или
2. Запустите локальный прокси (Clash, V2Ray, Happ и т.п.) и в `.env` укажите, например:
   - `PROXY_URL=http://127.0.0.1:7890`
   - `PROXY_URL=socks5://127.0.0.1:1080`

Адрес и порт смотрите в настройках вашего прокси-клиента (HTTP/SOCKS5).
| `OPENAI_API_KEY` | Ключ API |

## Команды бота

- `/start` — начать / новая цель
- `/status` — день, цель, ожидание ответа
- `/help` — справка

## Подключение ИИ (в будущем)

1. Реализуйте методы в `OpenAIAdvisor` (`bot/services/ai_provider.py`)
2. Установите `openai`: `pip install openai`
3. В `.env`: `AI_PROVIDER=openai`, `OPENAI_API_KEY=...`

ИИ сможет дополнять стандартные фразы персональными советами по вашей цели.

## Структура проекта

```
main.py                 # точка входа
bot/
  config.py             # настройки
  database.py           # SQLite
  handlers/             # команды и ответы
  services/
    ai_provider.py      # интерфейс ИИ
    daily.py            # логика вопросов
    scheduler.py        # ежедневная рассылка
data/bot.db             # создаётся автоматически
```
