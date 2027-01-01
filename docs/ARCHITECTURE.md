# NodeCore Architecture

## Overview

NodeCore — веб-платформа для мониторинга, управления и администрирования Linux-инфраструктуры.

В основе архитектуры лежат разделение ответственности, безопасность, расширяемость и простота развёртывания.

---

## Architectural Approach

### Modular Monolith

Backend NodeCore построен на основе модульного монолита.

Функциональные модули работают внутри одного приложения FastAPI и разделены по областям ответственности.

Основные модули:

- Authentication & Authorization.
- User Management.
- System Monitoring.
- Health Monitoring.

Преимущества выбранной архитектуры:

- Простота разработки и развёртывания.
- Разделение ответственности компонентов.
- Удобство тестирования.
- Возможность постепенного расширения системы.

---

## High-Level Architecture

```mermaid
flowchart TD
    Browser["Browser / React"]
    Nginx["Nginx"]
    API["FastAPI"]
    Security["Security"]
    Services["Application Services"]
    Repository["Repositories"]
    DB["PostgreSQL"]
    Linux["Linux / psutil"]

    Browser -->|HTTP| Nginx
    Nginx -->|API requests| API
    API --> Security
    API --> Services
    Security --> Repository
    Services --> Repository
    Services --> Linux
    Repository --> DB
```

React выполняется в браузере пользователя.

Nginx отвечает за раздачу статических файлов и проксирование API-запросов.

Backend выполняет обработку запросов, проверку прав доступа, бизнес-логику, сбор системной информации и взаимодействие с базой данных.

---

## Backend Architecture

Основные компоненты Backend располагаются в директории `backend/app/`.

| Directory | Responsibility |
|---|---|
| `main.py` | Создание и конфигурация приложения FastAPI |
| `api/` | HTTP-эндпоинты и обработка запросов |
| `services/` | Бизнес-логика приложения |
| `repositories/` | Доступ к данным |
| `models/` | SQLAlchemy-модели |
| `schemas/` | Pydantic-схемы, валидация и сериализация данных |
| `security/` | JWT, хеширование паролей и проверка прав доступа |
| `dependencies/` | Общие зависимости FastAPI |
| `db/` | Подключение к базе данных и управление сессиями |
| `core/` | Конфигурация, логирование и исключения |
| `middlewares/` | Промежуточная обработка HTTP-запросов |
| `utils/` | Вспомогательные функции |

### API Layer

Принимает HTTP-запросы, выполняет валидацию входных данных, вызывает необходимые сервисы и формирует HTTP-ответы.

### Service Layer

Содержит бизнес-логику приложения.

Отвечает за аутентификацию, управление пользователями и получение системных метрик.

### Repository Layer

Предоставляет методы взаимодействия с базой данных и отделяет операции с данными от бизнес-логики.

### Database Layer

Использует асинхронный SQLAlchemy для взаимодействия с PostgreSQL.

Управление структурой базы данных осуществляется через миграции Alembic.

### Request Processing

```mermaid
sequenceDiagram
    participant C as Client
    participant A as API
    participant S as Service
    participant R as Repository
    participant D as PostgreSQL

    C->>A: HTTP request
    A->>S: Validated data
    S->>R: Data operation
    R->>D: SQL query
    D-->>R: Result
    R-->>S: Model / data
    S-->>A: Result
    A-->>C: HTTP response
```

Схема отражает обработку типичного запроса к данным пользователей. Сами системные метрики собираются через SystemService без обращения к Repository.

---

## Frontend Architecture

Frontend представляет собой одностраничное веб-приложение (SPA), разработанное с использованием React и TypeScript.

Основные компоненты:

- React — пользовательский интерфейс.
- Axios — выполнение HTTP-запросов.
- Vite — разработка и сборка приложения.
- Dashboard — отображение системной информации.

Frontend получает данные через REST API и периодически обновляет отображаемые метрики.

Адрес Backend API определяется переменной `VITE_API_URL`.

При локальной разработке используется абсолютный адрес Backend, а в контейнерной конфигурации — относительный путь `/api/v1`.

---

## Authentication & Authorization

Для аутентификации используется JWT.

Основные механизмы безопасности:

- Хеширование паролей.
- JWT Access Token.
- JWT Refresh Token.
- Проверка подписи и срока действия токенов.
- Проверка активности пользователя.
- Ролевая модель User / Admin.

Access Token передаётся в HTTP-заголовке:

```http
Authorization: Bearer <access_token>
```

Проверка токена, получение пользователя и проверка его прав выполняются через зависимости FastAPI.

Доступ к системным метрикам разрешён активным аутентифицированным пользователям с ролями User и Admin.

---

## System Monitoring

Сбор системной информации выполняется с использованием psutil и стандартной библиотеки Python.

| Metric | Source |
|---|---|
| CPU Usage | `psutil.cpu_percent()` |
| RAM Usage | `psutil.virtual_memory()` |
| Disk Usage | `psutil.disk_usage("/")` |
| Hostname | `platform.node()` |
| Operating System | `platform.system()` |
| Kernel Version | `platform.release()` |
| Uptime | `psutil.boot_time()` и текущее время |

### CPU Collector

Для измерения загрузки процессора используется отдельный фоновый сборщик CPUCollector.

Сборщик выполняет периодические измерения, сохраняет последнее полученное значение и управляется через Lifespan FastAPI.

SystemService использует последнее измерение CPU совместно с остальными системными метриками.

Такой подход позволяет получать показатели CPU без блокировки HTTP-запросов на время измерения.

### System API

```http
GET /api/v1/system/info
```

Эндпоинт возвращает структурированную системную информацию в формате JSON.

Доступ к эндпоинту защищён JWT-аутентификацией.

При отсутствии необходимого измерения CPU возвращается HTTP 503.

### Container Monitoring Limitations

Docker-контейнеры используют ядро Linux-хоста, но имеют собственные пространства имён и могут обладать ограничениями ресурсов через cgroups.

При контейнерном запуске необходимо учитывать следующие особенности.

- CPU и RAM могут отражать общесистемные показатели, а не потребление ресурсов отдельным контейнером.
- Hostname обычно соответствует имени контейнера из-за изоляции UTS Namespace.
- Дисковые метрики относятся к файловой системе, доступной внутри контейнера.
- Версия ядра и uptime при стандартной конфигурации Docker обычно отражают окружение Linux-хоста.

Корректная интерпретация показателей требует учитывать Linux Namespaces, Cgroups и особенности файловой системы Docker.

---

## Logging & Error Handling

Для логирования используется библиотека Loguru.

Приложение регистрирует:

- HTTP-метод и путь запроса.
- Код ответа.
- Время обработки запроса.
- Ошибки приложения.
- Необработанные исключения.

Конфигурация логирования располагается в `backend/app/core/logger.py`.

Сообщения выводятся в терминал и записываются в `logs/app.log`.

Для файлового журнала используется ротация при достижении размера 10 МБ и хранение старых журналов в течение семи дней.

Для обработки ошибок используются глобальные обработчики исключений FastAPI.

Файловые журналы Backend не подключены к отдельному постоянному Docker Volume, поэтому их сохранность при удалении контейнера не гарантируется.

---

## Docker Infrastructure

Docker Compose объединяет три сервиса.

| Service | Technology | Container Port | Host Port |
|---|---|---|---|
| frontend | Nginx / React | 80 | 8080 |
| backend | FastAPI / Uvicorn | 8000 | 8000 |
| postgres | PostgreSQL | 5432 | POSTGRES_PORT |

Опубликованные порты привязаны к интерфейсу `127.0.0.1` для локального использования.

```mermaid
flowchart TD
    Browser["Browser :8080"]

    subgraph Docker["nodecore_default"]
        Nginx["Frontend / Nginx :80"]
        Static["HTML / JS / CSS"]
        Backend["FastAPI :8000"]
        DB["PostgreSQL :5432"]
        Volume["postgres_data"]

        Nginx --> Static
        Nginx -->|backend:8000| Backend
        Backend -->|postgres:5432| DB
        DB --> Volume
    end

    Browser --> Nginx
```

Сервисы взаимодействуют по именам внутри общей сети Docker.

### Multi-stage Build

Для сборки Frontend используется многоэтапный Dockerfile.

На первом этапе:

- Устанавливаются зависимости npm.
- Выполняется сборка приложения через Vite.
- Формируется директория `dist`.

На втором этапе:

- Используется образ Nginx.
- Копируются готовые статические файлы.
- Подключается конфигурация Nginx.

Такой подход уменьшает размер итогового образа и исключает инструменты сборки из контейнера Frontend.

### Reverse Proxy

Nginx выполняет две основные функции:

- Раздача статических файлов Frontend.
- Проксирование запросов `/api/v1/` в Backend.

API-запросы передаются по внутреннему адресу `http://backend:8000` с сохранением исходного пути.

### Service Dependencies

Порядок запуска сервисов управляется через `depends_on` и Healthcheck.

```mermaid
flowchart TD
    DB["PostgreSQL"]
    DBCheck["pg_isready"]
    Backend["Alembic / Uvicorn"]
    HTTPCheck["Backend Healthcheck"]
    Frontend["Nginx"]

    DB --> DBCheck
    DBCheck -->|healthy| Backend
    Backend --> HTTPCheck
    HTTPCheck -->|healthy| Frontend
```

PostgreSQL проверяется утилитой `pg_isready`.

Backend после готовности базы данных применяет миграции Alembic и запускает Uvicorn.

Healthcheck Backend выполняет HTTP-запрос к эндпоинту:

```http
GET /api/v1/health/db
```

Эндпоинт проверяет доступность базы данных посредством выполнения SQL-запроса `SELECT 1`.

Frontend запускается после успешной проверки Backend.

Healthcheck продолжает выполняться после запуска контейнеров. Статус unhealthy сам по себе не вызывает автоматического перезапуска.

### Persistent Storage

Данные PostgreSQL сохраняются в именованном томе `postgres_data`.

Обычное удаление контейнеров через `docker compose down` не удаляет этот том.

---

## Deployment Limitations

Базовая конфигурация приложения предназначена для локального развёртывания.

Для публичного использования необходимо дополнительно настроить HTTPS, управление секретами, сетевой доступ и хранение журналов.

Системные метрики отображают текущее состояние. История измерений и их долговременное хранение в рамках данной архитектуры отсутствуют.

---

## Further Development

Направления дальнейшего развития NodeCore описаны в [ROADMAP.md](ROADMAP.md).