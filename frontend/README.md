# NodeCore Frontend

Веб-интерфейс для мониторинга системных ресурсов и управления Linux-инфраструктурой.

## Technology Stack

- React
- TypeScript
- Vite
- Axios
- ESLint
- Nginx
- Docker

---

## Features

- Dashboard системных метрик.
- Отображение загрузки CPU.
- Отображение использования оперативной памяти и дискового пространства.
- Отображение hostname, операционной системы и времени работы.
- Периодическое обновление системной информации.
- Взаимодействие с Backend API.

---

## Environment Configuration

Перед локальным запуском создайте файл конфигурации в директории `frontend`:

```bash
cp .env.example .env.local
```

Если файл уже существует, перезаписывать его не требуется.

| Variable | Description | Example |
|---|---|---|
| `VITE_API_URL` | Базовый адрес Backend API | `http://localhost:8000/api/v1` |

Переменная `VITE_API_URL` является обязательной.

При контейнерной сборке используется относительный адрес:

```env
VITE_API_URL=/api/v1
```

Переменные с префиксом `VITE_` доступны в клиентском коде и подставляются во время сборки приложения.

Запрещается хранить в них пароли, токены и другие секретные данные.

---

## Local Development

Для локальной разработки необходимы Node.js и npm. Рекомендуемая версия Node.js указана в корневом файле `.nvmrc`.

Все команды данного раздела выполняются из директории `frontend`.

Установка зависимостей:

```bash
npm ci
```

Запуск сервера разработки:

```bash
npm run dev
```

Приложение доступно по адресу:

http://localhost:5173

Для получения системных метрик необходимо запустить Backend и PostgreSQL.

---

## Production Build

Сборка приложения:

```bash
npm run build
```

Готовые статические файлы сохраняются в директории `dist`.

Локальная проверка собранного приложения:

```bash
npm run preview
```

Приложение доступно по адресу:

http://localhost:4173

---

## Docker Deployment

Frontend интегрирован в Docker Compose совместно с Backend и PostgreSQL.

Для сборки и запуска всех сервисов выполните из корневой директории проекта:

```bash
docker compose up -d --build
```

Frontend доступен по адресу:

http://localhost:8080

Для обновления только Frontend при работающем Backend:

```bash
docker compose up -d --build --no-deps frontend
```

### Multi-stage Build

Dockerfile содержит два этапа сборки:

1. Node.js устанавливает зависимости и собирает приложение.
2. Nginx получает готовые статические файлы из директории `dist`.

Итоговый образ содержит Nginx, конфигурацию веб-сервера и собранное React-приложение.

### Nginx

Nginx используется для:

- Раздачи HTML, JavaScript и CSS.
- Поддержки клиентской маршрутизации React.
- Проксирования запросов `/api/v1/` в Backend.

Внутри Docker-сети Nginx взаимодействует с Backend по адресу:

```text
http://backend:8000
```

---

## Backend API

Для взаимодействия с Backend используется Axios.

Системная информация предоставляется через эндпоинт:

```http
GET /api/v1/system/info
```

Для обращения к защищённому системному API необходимо передавать действительный JWT Access Token:

```http
Authorization: Bearer <access_token>
```

---

## CORS Configuration

При локальной разработке Backend разрешает запросы со следующих адресов:

- `http://localhost:5173` — сервер разработки Vite.
- `http://localhost:4173` — локальный просмотр production-сборки.

При контейнерном запуске Frontend и проксируемый API доступны через один origin Nginx.

Настройки CORS находятся в `backend/app/main.py`.

---

## Code Quality

Проверка исходного кода:

```bash
npm run lint
```

Проверка TypeScript и сборка приложения:

```bash
npm run build
```

---

## Documentation

- [NodeCore README](../docs/README.md)
- [Architecture](../docs/ARCHITECTURE.md)
- [Developer Setup](../docs/DEVELOPER_SETUP.md)