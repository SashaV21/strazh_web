# Strazh — проверка рекламных объявлений

Веб-приложение для анализа рекламных фрагментов на соответствие законодательству РФ (ФЗ-38 и смежные акты).

**Стек:** FastAPI (backend), React + Vite (frontend), PostgreSQL, Redis, **Ollama** (LLM), RAG (Chroma).

---

## Быстрый старт (рекомендуется)

**PostgreSQL и Redis** — отдельные контейнеры Docker.  
**Ollama, RAG, API, frontend** — на хосте (как раньше).

Альтернатива «всё в Compose» — в конце README.

### Требования


| Компонент       | Версия                                                                |
| --------------- | --------------------------------------------------------------------- |
| Docker          | 24+ с Compose v2                                                      |
| Свободные порты | 5173, 5433, 6380, 8000, 8001, 11434                                   |
| Диск            | ~5 ГБ свободно для Ollama в Docker; иначе вариант B (Ollama на хосте) |


### 1. Зависимости

```bash
cd /path/to/strazh
uv sync --project services/app
uv sync --project services/rag
cd frontend && npm install && cd ..
cp .env.example .env
cp .env services/app/.env
cp .env services/rag/.env
```

В `services/app/.env`:

```env
DB_HOST=127.0.0.1
DB_PORT=5433
REDIS_URL=redis://127.0.0.1:6380/0
RAG_BASE_URL=http://127.0.0.1:8001
APP__FRONTEND_URL=http://127.0.0.1:5173
```

В `services/rag/.env`: `HOST_IP=127.0.0.1`, Redis DB `6380/1`.

### 2. Ollama (один раз)

```bash
ollama pull qwen2.5:3b-instruct-q4_K_M
```

### 3. Индекс RAG (если `services/rag/chroma_db` пустой)

```bash
cd services/rag && uv run python scripts/build_chroma.py && cd ../..
```

### 4. Запуск (5 терминалов)

**Терминал 1 — Ollama**

```bash
ollama serve
```

**Терминал 2 — PostgreSQL и Redis (отдельные Docker-контейнеры)**

```bash
docker rm -f strazh-db strazh-redis 2>/dev/null

docker run -d --name strazh-db \
  -e POSTGRES_DB=storazh_db \
  -e POSTGRES_USER=storazh_user \
  -e POSTGRES_PASSWORD=storazh_pass \
  -p 127.0.0.1:5433:5432 \
  postgres:16

docker run -d --name strazh-redis \
  -p 127.0.0.1:6380:6379 \
  redis:7-alpine
```

**Терминал 3 — RAG (порт 8001)**

```bash
cd services/rag
HOST_IP=127.0.0.1 PYTHONPATH=src uv run uvicorn rag.main:app --host 127.0.0.1 --port 8001
```

**Терминал 4 — API (порт 8000)**

```bash
cd services/app
PYTHONPATH=src uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

**Терминал 5 — Frontend (порт 5173)**

```bash
cd frontend && npm run dev
```

### 5. Открыть приложение


| Сервис            | URL                                                          |
| ----------------- | ------------------------------------------------------------ |
| **Frontend**      | [http://127.0.0.1:5173](http://127.0.0.1:5173)               |
| **API (Swagger)** | [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)     |
| **RAG health**    | [http://127.0.0.1:8001/health](http://127.0.0.1:8001/health) |
| **Ollama**        | [http://127.0.0.1:11434](http://127.0.0.1:11434)             |


### 6. Проверка

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8001/health
curl -s http://127.0.0.1:11434/api/tags | head -c 200

curl -s -X POST http://127.0.0.1:8000/api/strazh/v1/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"admin","password":"admin12345"}'
```

---

## Ollama в Docker

Ollama поднимается как сервис `**ollama**` в `docker-compose.yml`.

- **Порт на хосте:** `11434`
- **Том моделей:** `ollama_data` (модель сохраняется между перезапусками)
- **RAG** обращается к Ollama по имени сервиса: `http://ollama:11434` (переменная `HOST_IP=ollama`)

### Полезные команды Ollama

```bash
# Список моделей
curl http://127.0.0.1:11434/api/tags

# Логи Ollama
docker compose logs -f ollama

# Повторно скачать модель
docker compose run --rm ollama-pull

# Прогреть модель в памяти (быстрее первый анализ)
curl -s http://127.0.0.1:11434/api/generate \
  -d '{"model":"qwen2.5:3b-instruct-q4_K_M","prompt":"test","keep_alive":-1}'
```

### Ollama на хосте (без Docker) — альтернатива

Если RAG запускаете локально, а Ollama — на машине:

```bash
ollama pull qwen2.5:3b-instruct-q4_K_M
ollama serve
```

В `services/rag/.env` укажите `HOST_IP=127.0.0.1`.

---

## Учётные записи по умолчанию

Создаются при старте API (`seed`).


| Логин     | Пароль         | Роль   | Возможности                                 |
| --------- | -------------- | ------ | ------------------------------------------- |
| **admin** | **admin12345** | admin  | Админ-панель, тарифы пользователей, контент |
| **demo**  | **demo12345**  | lawyer | Помощник, блог, база знаний, статистика     |


Вход: **логин** или **email**.

### Тарифы


| Тариф               | Проверки   | Разделы                                  |
| ------------------- | ---------- | ---------------------------------------- |
| **Пробный (trial)** | 5          | Помощник, аккаунт                        |
| **Базовый (basic)** | без лимита | Помощник, аккаунт                        |
| **Про (pro)**       | без лимита | + блог, база знаний, статистика, очередь |


Смену тарифа `basic` / `pro` выполняет **только администратор** (`/admin/users`). Обычный пользователь не может выбрать платный тариф сам.

### Новые пользователи

Регистрация → подтверждение email → автоматически **trial** (5 проверок).

---

## Почта (подтверждение регистрации)

Для Docker добавьте в `docker-compose.yml` в сервис `app` (или через `env_file`):

```env
SMTP_ENABLED=true
SMTP_HOST=smtp.yandex.ru
SMTP_PORT=465
SMTP_USE_SSL=true
SMTP_USE_TLS=false
SMTP_USER=ваш@yandex.ru
SMTP_PASSWORD=пароль_приложения
SMTP_FROM_EMAIL=ваш@yandex.ru
```

Без SMTP код подтверждения пишется в логи: `docker compose logs -f app`.

---

## Остановка и перезапуск

```bash
# Остановить стек
docker compose down

# Остановить и удалить данные БД/Ollama (осторожно!)
docker compose down -v

# Перезапуск
docker compose up -d --build
```

---

## Локальная разработка (без Docker)

Если нужен hot-reload frontend/backend:

```bash
uv sync --project services/app
uv sync --project services/rag
cd frontend && npm install && cd ..

# Терминал 1 — Ollama (или используйте docker compose up ollama -d)
ollama serve

# Терминал 2 — только БД и Redis
docker compose up -d db redis

# Терминал 3 — RAG
cd services/rag
HOST_IP=127.0.0.1 PYTHONPATH=src uv run uvicorn rag.main:app --host 127.0.0.1 --port 8001

# Терминал 4 — API
cd services/app
PYTHONPATH=src uv run uvicorn app.main:app --host 127.0.0.1 --port 8000

# Терминал 5 — Frontend
cd frontend && npm run dev
```

Порты: PostgreSQL **5433**, Redis **6380** (см. `docker-compose.yml`).

---

## Структура проекта

```
strazh/
├── frontend/              # React (Vite), в Docker — nginx :5173
├── services/app/          # FastAPI API :8000
├── services/rag/          # RAG + Chroma :8001
├── packages/strazh-contracts/
├── docker-compose.yml     # Ollama + весь стек
├── scripts/warmup_nir.sh
└── .env.example
```

### Сервисы Docker Compose


| Сервис        | Назначение                                          |
| ------------- | --------------------------------------------------- |
| `ollama`      | LLM-сервер (профиль `with-ollama`)                  |
| `ollama-pull` | Одноразовая загрузка модели (профиль `with-ollama`) |
| `db`          | PostgreSQL                                          |
| `redis`       | Кэш                                                 |
| `rag`         | Анализ текстов (Ollama + Chroma)                    |
| `app`         | Основной API                                        |
| `frontend`    | UI (nginx)                                          |
| `rag-init`    | Сборка Chroma (`--profile init`)                    |
| `app-worker`  | ARQ worker (`--profile prod`)                       |


---

## Профили

```bash
# Полный стек с Ollama в Docker
docker compose --profile with-ollama up -d --build

# Стек + Ollama на хосте
OLLAMA_HOST=host.docker.internal docker compose up -d --build

# Пересобрать индекс Chroma
docker compose --profile init run --rm rag-init

# Фоновый worker анализа (prod)
docker compose --profile prod up -d app-worker
```

---

## Полезные команды

```bash
docker compose ps
docker compose logs -f app rag ollama
chmod +x scripts/warmup_nir.sh && ./scripts/warmup_nir.sh
cd frontend && npm run build   # сборка без Docker
```

Продакшен: сильный `AUTH_JWT_SECRET_STR`, реальный SMTP, HTTPS перед nginx.