# NodeCore

> Modern platform for Linux server management and infrastructure administration.

NodeCore — учебный инженерный проект по разработке веб-платформы для мониторинга, управления и администрирования Linux-серверов.

Проект объединяет backend-разработку, работу с Linux, сетевые технологии, контейнеризацию и информационную безопасность.

---

## Goals

- Создание расширяемой платформы управления Linux-инфраструктурой.
- Изучение архитектуры серверных приложений.
- Изучение Linux, Docker и сетевого взаимодействия.
- Реализация механизмов аутентификации, авторизации и защиты данных.
- Получение опыта командной разработки.

---

## Version 0.2 — Server Monitoring

Основная цель версии — получение системной информации и отображение метрик через веб-интерфейс.

---

## Features

### Authentication & Authorization

- Регистрация и аутентификация пользователей.
- JWT Access Token и Refresh Token.
- Хеширование паролей.
- Ролевая модель User / Admin.
- Управление профилем пользователя.
- Защита эндпоинтов системных метрик.

### System Monitoring

- Фоновый сбор показателей загрузки CPU.
- Мониторинг оперативной памяти.
- Мониторинг дискового пространства.
- Получение hostname.
- Получение информации об операционной системе и ядре Linux.
- Получение времени работы системы (Uptime).

### Frontend

- Веб-интерфейс на React.
- Dashboard системных метрик.
- Автоматическое обновление данных.
- Взаимодействие с Backend API через Axios.

### Infrastructure

- Контейнеризация Frontend, Backend и PostgreSQL.
- Многоэтапная сборка Frontend.
- Nginx Reverse Proxy.
- Управление сервисами через Docker Compose.
- Проверки готовности сервисов (Healthcheck).
- Миграции базы данных.
- Логирование и обработка ошибок.
- Автоматизированное тестирование и CI.

---

## Technology Stack

### Backend

- Python
- FastAPI
- SQLAlchemy
- Alembic
- PostgreSQL
- Pydantic
- psutil
- PyJWT
- Loguru

### Frontend

- React
- TypeScript
- Vite
- Axios

### Infrastructure

- Linux
- Docker
- Docker Compose
- Nginx
- GitHub Actions

### Testing & Quality

- pytest
- Ruff
- ESLint

---

## Repository Structure

```text
NodeCore/
├── backend/
├── frontend/
├── docs/
│   ├── README.md
│   ├── ARCHITECTURE.md
│   ├── DEVELOPER_SETUP.md
│   ├── CONTRIBUTING.md
│   ├── ROADMAP.md
│   └── VISION.md
├── migrations/
├── scripts/
├── tests/
├── .github/
├── .env.example
├── Dockerfile
├── compose.yaml
├── alembic.ini
├── pyproject.toml
├── uv.lock
└── LICENSE
```

---

## Getting Started

Для контейнерного запуска необходимы Git, Docker и Docker Compose.

После клонирования репозитория и настройки корневого файла `.env` выполните:

```bash
docker compose up -d --build
```

- Dashboard — http://localhost:8080
- Backend API — http://localhost:8000
- Swagger UI — http://localhost:8000/docs

Подробная инструкция доступна в [DEVELOPER_SETUP.md](DEVELOPER_SETUP.md).

---

## Monitoring Limitations

При запуске Backend внутри Docker системные метрики зависят от изоляции контейнера. Некоторые показатели относятся к Linux-хосту, другие — к окружению контейнера.

Подробнее особенности мониторинга описаны в [ARCHITECTURE.md](ARCHITECTURE.md).

---

## Documentation

- [VISION.md](VISION.md) — долгосрочное видение проекта.
- [ROADMAP.md](ROADMAP.md) — план развития.
- [ARCHITECTURE.md](ARCHITECTURE.md) — архитектура приложения.
- [DEVELOPER_SETUP.md](DEVELOPER_SETUP.md) — настройка окружения и запуск.
- [CONTRIBUTING.md](CONTRIBUTING.md) — правила командной разработки.
- [Frontend README](../frontend/README.md) — документация Frontend.

---

## Development Workflow

- Git Flow.
- Feature Branches.
- Pull Requests.
- Code Review.
- CI.
- Documentation First.

---

## Philosophy

NodeCore развивается итерационно. Каждая новая технология внедряется для решения конкретной инженерной задачи.

Основными приоритетами проекта являются безопасность, надёжность, расширяемость и качество архитектурных решений.

---

## License

This project is licensed under the MIT License.