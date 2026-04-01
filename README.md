# Review Analytics MVP

MVP web-сервис для отзывов с аналитикой на Python (FastAPI).

## 🚀 Возможности

- **Регистрация и аутентификация пользователей** через JWT
- **CRUD для продуктов** (только для администраторов)
- **Система отзывов** с рейтингами 1-5
- **Асинхронный анализ тональности** отзывов
- **Обработка изображений** с загрузкой в MinIO
- **Автоматический расчет рейтинга** продуктов
- **RESTful API** с автоматической документацией

## 🏗️ Архитектура

```
[FastAPI Backend] → [PostgreSQL] (основная БД)
                ↓
                [Redis] (кэш, брокер задач)
                ↓
           [Celery Worker] (фоновые задачи)
                ↓
            [MinIO] (хранение изображений)
```

## 🛠️ Стек технологий

- **Backend**: FastAPI, SQLAlchemy 2.0 (async), Alembic
- **База данных**: PostgreSQL
- **Кэш и очереди**: Redis, Celery
- **Хранилище**: MinIO (S3-совместимое)
- **Аутентификация**: JWT (python-jose), bcrypt
- **ML**: Базовый анализ тональности
- **Контейнеризация**: Docker, Docker Compose

## 📦 Быстрый старт

### 1. Клонирование и настройка

```bash
git clone <repository>
cd review_analytics_mvp
cp .env.example .env
```

### 2. Запуск сервисов

```bash
docker-compose up -d
```

### 3. Выполнение миграций

```bash
docker-compose exec backend alembic upgrade head
```

### 4. Создание администратора

```bash
docker-compose exec backend python scripts/create_admin.py
```

### 5. Заполнение тестовыми данными

```bash
docker-compose exec backend python scripts/seed_data.py
```

## 🧪 Проверка работоспособности

### 1. Проверка API

```bash
# Запуск тестов
docker-compose exec backend python scripts/test_api.py
```

### 2. Документация API

Откройте в браузере:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 3. Примеры запросов

```bash
# Регистрация пользователя
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password123"}'

# Вход
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=password123"

# Получение списка продуктов
curl "http://localhost:8000/api/v1/products/"

# Создание отзыва (требует авторизации)
curl -X POST "http://localhost:8000/api/v1/reviews/" \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"product_id": "<product_id>", "text": "Отличный продукт!", "rating": 5}'
```

## 📊 Тестовые данные

После запуска `seed_data.py` будут созданы:

**Пользователи:**
- user1@example.com (password123)
- user2@example.com (password123)  
- user3@example.com (password123)

**Продукты:**
- iPhone 15 Pro
- MacBook Air M2
- AirPods Pro
- iPad Air
- Apple Watch Series 9

**Отзывы:** 8 тестовых отзывов с разными рейтингами

## 🔧 Разработка

### Локальная разработка

```bash
# Установка зависимостей
poetry install

# Запуск PostgreSQL, Redis, MinIO
docker-compose up postgres redis minio -d

# Миграции
alembic upgrade head

# Запуск бэкенда
uvicorn src.main:app --reload

# Запуск Celery worker (в другом терминале)
celery -A src.core.celery_app worker --loglevel=info
```

### Структура проекта

```
src/
├── api/v1/          # Эндпоинты API
├── core/            # Ядро приложения (security, celery)
├── models/          # SQLAlchemy модели
├── schemas/         # Pydantic схемы
├── services/        # Бизнес-логика
├── db/              # Работа с БД
├── tasks/           # Celery задачи
└── utils/           # Утилиты
```

## 🚀 Production

### Рекомендации для production

1. **База данных**: Используйте управляемый PostgreSQL (AWS RDS, etc.)
2. **Redis**: Используйте управляемый Redis (AWS ElastiCache)
3. **MinIO**: Замените на AWS S3 или другой объектный storage
4. **HTTPS**: Настройте SSL/TLS (например, через Traefik)
5. **Мониторинг**: Добавьте Sentry для ошибок, Prometheus + Grafana для метрик

### Переменные окружения для production

```bash
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/dbname
REDIS_URL=redis://host:6379/0
SECRET_KEY=<strong-secret-key>
MINIO_ENDPOINT=s3.amazonaws.com
MINIO_SECURE=true
DEBUG=false
```

## 📝 API Documentation

### Эндпоинты

#### Аутентификация
- `POST /api/v1/auth/register` - Регистрация
- `POST /api/v1/auth/login` - Вход
- `GET /api/v1/auth/me` - Текущий пользователь

#### Продукты
- `GET /api/v1/products/` - Список продуктов
- `GET /api/v1/products/{id}` - Детали продукта
- `POST /api/v1/products/` - Создать продукт (admin)
- `PUT /api/v1/products/{id}` - Обновить продукт (admin)
- `DELETE /api/v1/products/{id}` - Удалить продукт (admin)

#### Отзывы
- `GET /api/v1/reviews/product/{product_id}` - Отзывы продукта
- `GET /api/v1/reviews/my` - Мои отзывы
- `POST /api/v1/reviews/` - Создать отзыв
- `PUT /api/v1/reviews/{id}` - Обновить отзыв
- `DELETE /api/v1/reviews/{id}` - Удалить отзыв

## 🤝 Вклад

Contributions are welcome! Пожалуйста, создайте issue или pull request.

## 📄 Лицензия

MIT License
