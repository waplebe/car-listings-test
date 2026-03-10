## Car Listings Test Project

### Запуск

- **1. Скопировать переменные окружения**
  - `cp .env.example .env`
  - При необходимости отредактировать значения.

- **2. Запуск всего проекта**
  - `docker-compose up --build`

- **3. Доступы**
  - Backend API: `http://localhost:8000`
    - `POST /api/login` (form-data / x-www-form-urlencoded: `username`, `password`)
    - `GET /api/cars` (Authorization: `Bearer <JWT>`)
  - Frontend SPA: `http://localhost:5173`
    - `/login` — форма входа
    - `/` — защищённая таблица авто
  - БД: PostgreSQL на `localhost:5432`

### Администратор по умолчанию

- **Логин**: `admin`
- **Пароль**: `admin`

Создаётся автоматически при старте backend через скрипт `app/seed_admin.py` (после миграций Alembic).

### Архитектура

- **Backend (FastAPI)**
  - Модели: `User`, `Car`.
  - Миграции: Alembic (`alembic/versions/0001_create_users_and_cars.py`).
  - Авторизация:
    - `POST /api/login` — принимает `username` / `password`, возвращает JWT (HS256).
    - `GET /api/cars` — защищённый эндпоинт, доступен только с валидным JWT.
  - Скрапер:
    - Воркер `app/scraper/worker.py` периодически обращается к `carsensor.net` (демонстрационный вызов) и upsert-ит объявления в таблицу `cars`.
    - Реализована простая retry-логика при сетевых ошибках.

- **Frontend (React + Vite + MUI)**
  - `/login` — форма входа, сохраняет JWT в `localStorage`.
  - `/` — защищённый роут, таблица автомобилей из `/api/cars`.
  - Аутентификация: проверка токена в `localStorage`, перенаправление на `/login` при его отсутствии.

- **Telegram-бот**
  - Запускается из сервиса `bot` в `docker-compose`.
  - Принимает текстовые запросы в свободной форме.
  - Использует LLM API (function calling-подход) для извлечения фильтров:
    - `make` (марка)
    - `color` (цвет)
    - `max_price` (макс. цена)
  - Делает запрос в БД PostgreSQL и возвращает человекочитаемый список подходящих авто.
  - При отсутствии `LLM_API_KEY` используется простой эвристический парсер (fallback), чтобы бот оставался работоспособным.

### Основные решения

- **Backend**
  - FastAPI + SQLAlchemy 2.x + Alembic.
  - JWT-аутентификация, сидинг администратора через отдельный скрипт.
  - Отдельный воркер-скрапер как сервис в `docker-compose`.

- **Frontend**
  - React SPA на Vite, MUI для быстрой сборки приятного интерфейса.
  - Минимальное, но наглядное состояние/роутинг (React Router).

- **Telegram-бот**
  - `python-telegram-bot` 21.x.
  - Поддержка LLM через HTTP API (по умолчанию ориентир на OpenAI-совместимый `/chat/completions`).
  - Бизнес-логика поиска целиком в БД (без обращения к backend API) для простоты.

