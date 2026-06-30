# 📅 appointment-telegram-bot

Telegram-бот для онлайн-записи клиентов к специалистам (барбершоп, салон красоты,
массаж, клиника и т.п.) с административной панелью и REST API.

Проект демонстрирует промышленный подход: чистая архитектура, разделение на слои,
асинхронный стек, миграции, тесты, Docker и автодокументация API.

---

## ✨ Возможности

### Telegram-бот (для клиентов)
1. 🏠 Стартовое меню.
2. 🧴 Выбор услуги.
3. 👤 Выбор специалиста.
4. 📆 Выбор даты и времени (свободные слоты считаются автоматически).
5. ✅ Подтверждение записи.
6. ❌ Отмена записи.
7. 📋 Просмотр своих записей.
8. 🔔 Уведомления пользователю (с журналированием в `NotificationLog`).

### Админ-режим (внутри бота)
- 📋 Просмотр всех записей.
- 🔁 Изменение статуса записи (подтвердить / выполнить / отменить).
- ➕ Добавление услуги.
- ➕ Добавление специалиста.

### Админский REST API (FastAPI + Swagger)
- `GET /api/services`, `POST /api/services`
- `GET /api/specialists`, `POST /api/specialists`
- `GET /api/appointments`, `GET /api/appointments/{id}`, `PATCH /api/appointments/{id}/status`
- Интерактивная документация: **`http://localhost:8000/docs`**

---

## 🧱 Архитектура

```
app/
├── config.py            # настройки из окружения (pydantic-settings)
├── database.py          # async-движок и фабрика сессий SQLAlchemy
├── models/              # ORM-модели: User, Service, Specialist, Appointment, NotificationLog
├── schemas/             # Pydantic-схемы (валидация / сериализация API)
├── services/            # 🧠 бизнес-логика (слой services), независим от Telegram/HTTP
│   ├── appointment_service.py
│   ├── service_service.py
│   ├── specialist_service.py
│   ├── user_service.py
│   └── notification_service.py
├── api/                 # FastAPI: роутеры + зависимости
├── bot/                 # aiogram 3: хендлеры, клавиатуры, FSM-состояния
└── seed.py              # демонстрационные данные
alembic/                 # миграции БД
tests/                   # pytest-тесты бизнес-логики
```

Ключевой принцип — **слой `services` не знает ни про Telegram, ни про HTTP**.
И бот (aiogram), и API (FastAPI) вызывают один и тот же код бизнес-логики, что
делает систему легко тестируемой и расширяемой.

### Стек
- **Python 3.12**
- **aiogram 3** — Telegram-бот (long polling, FSM)
- **FastAPI** — админский REST API + Swagger/OpenAPI
- **PostgreSQL** + **SQLAlchemy 2 (async)** + **Alembic**
- **Docker / docker-compose**
- **pytest** (тесты на in-memory SQLite — не требуют запущенной БД)

---

## 🚀 Быстрый старт (Docker)

### 1. Получите токен Telegram-бота
1. Откройте [@BotFather](https://t.me/BotFather) в Telegram.
2. Отправьте `/newbot`, задайте имя и username бота.
3. Скопируйте полученный токен вида `123456789:AAExxxxxxxxxxxxxxxxxxx`.

### 2. Узнайте свой Telegram ID
Напишите боту [@userinfobot](https://t.me/userinfobot) — он пришлёт ваш числовой ID.
Этот ID нужно указать в `ADMIN_IDS`, чтобы получить доступ к админ-режиму.

### 3. Настройте окружение
```bash
cp .env.example .env
```
Откройте `.env` и заполните:
```dotenv
BOT_TOKEN=123456789:AAExxxxxxxxxxxxxxxxxxx
ADMIN_IDS=123456789
```

### 4. Запустите проект
```bash
docker compose up --build
```

Что произойдёт автоматически:
- поднимется PostgreSQL;
- применятся миграции Alembic (`alembic upgrade head`);
- загрузятся seed-данные (услуги, специалисты, демо-запись);
- запустится FastAPI (`http://localhost:8000/docs`);
- запустится Telegram-бот (long polling).

Откройте своего бота в Telegram и отправьте `/start`.

---

## 🧪 Запуск тестов

Тесты используют in-memory SQLite и не требуют PostgreSQL:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest
```

Ожидаемый результат: `11 passed`.

---

## 🛠 Локальный запуск без Docker

```bash
# 1. Поднимите PostgreSQL (или используйте только сервис db из compose):
docker compose up -d db

# 2. Установите зависимости
pip install -r requirements.txt

# 3. Настройте .env (DATABASE_URL уже указывает на localhost при локальном запуске)
#    Например: DATABASE_URL=postgresql+asyncpg://appointment:appointment@localhost:5432/appointment

# 4. Примените миграции и seed
alembic upgrade head
python -m app.seed

# 5. Запустите API и бота (в разных терминалах)
uvicorn app.api.main:app --reload
python -m app.bot.main
```

---

## 📡 Примеры API-запросов

Все запросы требуют заголовок `X-Admin-Token` (значение из `.env`,
переменная `ADMIN_API_TOKEN`).

**Список услуг:**
```bash
curl -H "X-Admin-Token: super-secret-admin-token" \
     http://localhost:8000/api/services
```

**Добавить услугу:**
```bash
curl -X POST http://localhost:8000/api/services \
     -H "X-Admin-Token: super-secret-admin-token" \
     -H "Content-Type: application/json" \
     -d '{"name": "Окрашивание", "description": "Сложное окрашивание", "duration_minutes": 120, "price": 4500}'
```

**Добавить специалиста:**
```bash
curl -X POST http://localhost:8000/api/specialists \
     -H "X-Admin-Token: super-secret-admin-token" \
     -H "Content-Type: application/json" \
     -d '{"name": "Ольга Кузнецова", "position": "Колорист", "description": "Стаж 8 лет"}'
```

**Список записей (с фильтром по статусу):**
```bash
curl -H "X-Admin-Token: super-secret-admin-token" \
     "http://localhost:8000/api/appointments?status=pending"
```

**Изменить статус записи:**
```bash
curl -X PATCH http://localhost:8000/api/appointments/1/status \
     -H "X-Admin-Token: super-secret-admin-token" \
     -H "Content-Type: application/json" \
     -d '{"status": "confirmed"}'
```

---

## 🗂 Модели данных

| Модель | Назначение |
|---|---|
| `User` | Клиент Telegram (telegram_id, имя, флаг администратора) |
| `Service` | Услуга (название, длительность, цена) |
| `Specialist` | Специалист (имя, должность) |
| `Appointment` | Запись: пользователь + услуга + специалист + время + статус |
| `NotificationLog` | Журнал отправленных уведомлений |

Статусы записи: `pending` → `confirmed` → `completed`, либо `cancelled`.

---

## 🔧 Переменные окружения

См. [.env.example](.env.example). Основные:

| Переменная | Описание |
|---|---|
| `BOT_TOKEN` | Токен бота от @BotFather |
| `ADMIN_IDS` | Telegram ID администраторов через запятую |
| `DATABASE_URL` | DSN PostgreSQL (async, asyncpg) |
| `ADMIN_API_TOKEN` | Токен для заголовка `X-Admin-Token` админского API |

---

## 📦 Публикация на GitHub

```bash
git init
git add .
git commit -m "feat: appointment telegram bot — initial release"
git branch -M main
git remote add origin git@github.com:<username>/appointment-telegram-bot.git
git push -u origin main
```

> Файл `.env` исключён в `.gitignore` — в репозиторий попадёт только `.env.example`.
> Перед коммитом убедитесь, что реальный токен бота не попал в историю.

История проекта собрана осмысленными коммитами по
[Conventional Commits](https://www.conventionalcommits.org/) — см. `git log`.

---

## 📄 Лицензия

MIT — см. [LICENSE](LICENSE).
