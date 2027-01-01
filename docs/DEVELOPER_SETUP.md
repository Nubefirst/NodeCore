# NodeCore — настройка окружения разработчика

Руководство описывает запуск NodeCore через Docker Compose, локальную разработку Backend и Frontend, а также диагностику распространённых проблем.

---

## Requirements

Для запуска приложения через Docker необходимы:

- Git.
- Docker.
- Docker Compose.

Для локальной разработки дополнительно необходимы:

- Python 3.12 или выше.
- uv.
- Node.js.
- npm.

Рекомендуемые версии Python и Node.js указаны в файлах `.python-version` и `.nvmrc`.

Проверка установленных инструментов:

```bash
git --version
docker --version
docker compose version
```

Для локальной разработки:

```bash
uv --version
node --version
npm --version
```

---

## 1. Клонирование репозитория

```bash
git clone https://github.com/Nubefirst/NodeCore.git
cd NodeCore
```

Команды Docker Compose и Backend необходимо выполнять из корневой директории проекта. Команды npm выполняются из директории `frontend`.

---

## 2. Настройка переменных окружения

При первой настройке создайте файл `.env` из предоставленного примера.

Linux и macOS:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Если файл `.env` уже существует, повторно копировать его не требуется.

### Backend Environment

| Variable | Description |
|---|---|
| `APP_NAME` | Название приложения |
| `APP_VERSION` | Версия приложения |
| `DEBUG` | Режим отладки |
| `JWT_SECRET_KEY` | Секретный ключ JWT |
| `POSTGRES_DB` | Название базы данных |
| `POSTGRES_USER` | Пользователь PostgreSQL |
| `POSTGRES_PASSWORD` | Пароль PostgreSQL |
| `POSTGRES_PORT` | Порт PostgreSQL на хосте |
| `DATABASE_URL` | Строка подключения к базе данных |

Для генерации секретного JWT-ключа выполните:

```bash
docker run --rm python:3.13-slim python -c "import secrets; print(secrets.token_hex(32))"
```

Полученное значение необходимо указать в `JWT_SECRET_KEY`.

Для генерации пароля PostgreSQL можно использовать:

```bash
docker run --rm python:3.13-slim python -c "import secrets; print(secrets.token_hex(16))"
```

Укажите полученное значение в `POSTGRES_PASSWORD` и обновите пароль в `DATABASE_URL`.

При локальном запуске Backend строка подключения должна использовать адрес `localhost` или `127.0.0.1` и опубликованный порт PostgreSQL.

При запуске через Docker Compose Backend автоматически получает адрес базы данных `postgres:5432`.

Файлы `.env`, пароли и секретные ключи запрещается добавлять в Git.

---

## 3. Запуск через Docker Compose

Docker Compose обеспечивает сборку и запуск всех компонентов NodeCore — Frontend, Backend и PostgreSQL.

Проверка конфигурации:

```bash
docker compose config --quiet
docker compose config --services
```

Сборка и запуск сервисов:

```bash
docker compose up -d --build
```

Проверка состояния контейнеров:

```bash
docker compose ps
```

Docker Compose обеспечивает следующий порядок запуска:

1. Запуск PostgreSQL.
2. Проверка готовности базы данных.
3. Применение миграций Alembic.
4. Запуск Backend.
5. Проверка работоспособности Backend.
6. Запуск Frontend.

### Application URLs

| Component | URL |
|---|---|
| Dashboard | http://localhost:8080 |
| Backend API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| Database Healthcheck | http://localhost:8080/api/v1/health/db |

Проверка Backend напрямую:

```bash
curl -i http://localhost:8000/api/v1/health/db
```

Проверка Backend через Nginx:

```bash
curl -i http://localhost:8080/api/v1/health/db
```

Проверка доступности Frontend:

```bash
curl -I http://localhost:8080
```

Для получения системных метрик через `/api/v1/system/info` необходимо передать действительный JWT Access Token активного пользователя. Для ручной проверки API можно использовать Swagger UI.

В Windows PowerShell для выполнения HTTP-проверок можно использовать `curl.exe`.

Остановка приложения с сохранением данных PostgreSQL:

```bash
docker compose down
```

---

## 4. Локальная разработка Backend

При локальной разработке Backend запускается через uv, а PostgreSQL продолжает работать в Docker.

Если приложение запущено через Docker Compose, остановите контейнеры Backend и Frontend:

```bash
docker compose stop frontend backend
```

Установите зависимости:

```bash
uv sync
```

Запустите PostgreSQL и дождитесь его готовности:

```bash
docker compose up -d --wait postgres
```

Убедитесь, что `DATABASE_URL` использует локальный адрес и порт из `POSTGRES_PORT`.

Примените миграции:

```bash
uv run alembic upgrade head
```

Запустите Backend:

```bash
uv run uvicorn backend.app.main:app --reload
```

Backend будет доступен по адресу `http://localhost:8000`.

Флаг `--reload` обеспечивает автоматическую перезагрузку приложения при изменении исходного кода.

---

## 5. Локальная разработка Frontend

Откройте отдельный терминал.

```bash
cd frontend
```

Если локальная конфигурация отсутствует, создайте её:

```bash
cp .env.example .env.local
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env.local
```

Укажите адрес Backend API:

```env
VITE_API_URL=http://localhost:8000/api/v1
```

Установите зависимости:

```bash
npm ci
```

Запустите сервер разработки:

```bash
npm run dev
```

Frontend будет доступен по адресу `http://localhost:5173`.

### Production Build

Для сборки Frontend выполните:

```bash
npm run build
```

Результат сборки сохраняется в директории `dist`.

Для локальной проверки собранного приложения:

```bash
npm run preview
```

Приложение будет доступно по адресу `http://localhost:4173`.

### Docker Build Configuration

При контейнерном запуске переменная `VITE_API_URL` задаётся через аргумент сборки Dockerfile.

```dockerfile
ARG VITE_API_URL=/api/v1
```

Относительный адрес позволяет браузеру отправлять API-запросы через Nginx на том же адресе, с которого было загружено приложение.

Переменные с префиксом `VITE_` подставляются во время сборки и доступны в клиентском коде.

Запрещается хранить в них пароли, JWT-токены и другие секреты.

---

## 6. Testing & Code Quality

### Backend

Запуск тестов:

```bash
uv run python -m pytest -q
```

Проверка исходного кода:

```bash
uv run ruff check .
```

Проверка форматирования:

```bash
uv run ruff format --check .
```

### Frontend

Из директории `frontend`:

```bash
npm run lint
npm run build
```

Перед созданием Pull Request необходимо убедиться в успешном прохождении соответствующих проверок.

---

## 7. Docker Compose Commands

| Command | Description |
|---|---|
| `docker compose build` | Собрать образы |
| `docker compose up -d` | Создать или обновить и запустить контейнеры |
| `docker compose up -d --build` | Пересобрать образы и запустить сервисы |
| `docker compose up -d --build --no-deps frontend` | Пересобрать и обновить Frontend без запуска его зависимостей |
| `docker compose ps` | Проверить состояние контейнеров |
| `docker compose ps -a` | Показать все контейнеры проекта |
| `docker compose logs -f backend` | Просматривать логи Backend |
| `docker compose exec backend sh` | Открыть оболочку внутри Backend |
| `docker compose stop` | Остановить контейнеры |
| `docker compose start` | Запустить остановленные контейнеры |
| `docker compose restart` | Перезапустить контейнеры |
| `docker compose down` | Удалить контейнеры и сеть проекта |

Данные PostgreSQL сохраняются в именованном томе `postgres_data`.

**Внимание:** команда `docker compose down -v` удаляет именованный том проекта вместе с данными PostgreSQL.

---

## 8. Database Migrations

Создание миграции:

```bash
uv run alembic revision --autogenerate -m "migration description"
```

Применение миграций:

```bash
uv run alembic upgrade head
```

Просмотр текущей ревизии:

```bash
uv run alembic current
```

Откат последней миграции:

```bash
uv run alembic downgrade -1
```

Перед откатом необходимо учитывать возможное влияние миграции на существующие данные.

---

## 9. Troubleshooting

### Address already in use

Необходимый порт занят другим процессом или контейнером.

Linux:

```bash
ss -ltnp
docker compose ps -a
```

### PostgreSQL authentication failed

Проверьте соответствие параметров `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` и `DATABASE_URL`.

При изменении `POSTGRES_PASSWORD` учитывайте, что эта переменная используется при первоначальной инициализации PostgreSQL.

Изменение `.env` не изменяет пароль пользователя существующей базы данных автоматически.

Не удаляйте Docker Volume с данными для устранения ошибки аутентификации.

### Backend is unavailable

Проверьте состояние контейнера и журналы:

```bash
docker compose ps -a
docker compose logs --tail=50 backend
```

Проверьте доступность API:

```bash
curl -i http://localhost:8000/api/v1/health/db
```

### Nginx returns 502 Bad Gateway

Проверьте журналы Frontend и Backend:

```bash
docker compose logs --tail=50 frontend
docker compose logs --tail=50 backend
```

Проверьте доступность Backend изнутри контейнера Frontend:

```bash
docker compose exec frontend wget -S -O- http://backend:8000/api/v1/health/db
```

Проверьте конфигурацию Nginx:

```bash
docker compose exec frontend nginx -t
```

### ModuleNotFoundError

Убедитесь, что команды выполняются из корневой директории проекта.

```bash
uv sync
uv run python -m pytest -q
```

---

## 10. Security Notes

- Используйте уникальный JWT-секрет и надёжный пароль PostgreSQL.
- Не добавляйте конфиденциальные данные в Git.
- Не храните секреты в переменных с префиксом `VITE_`.
- Ограничивайте доступ к опубликованным портам.
- Отключайте режим отладки при публичном развёртывании.

Базовая конфигурация предназначена для локальной разработки и тестирования.

Публичное развёртывание требует дополнительной настройки безопасности, включая HTTPS, управление секретами и сетевым доступом.

---

## License

Проект распространяется по лицензии MIT.