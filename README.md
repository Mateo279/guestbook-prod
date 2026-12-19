# Гостевая книга

[![CI/CD](https://github.com/Mateo279/guestbook-prod/actions/workflows/ci.yml/badge.svg)](https://github.com/Mateo279/guestbook-prod/actions/workflows/ci.yml)

Небольшой сервис на **FastAPI + PostgreSQL**: можно оставить сообщение и посмотреть все оставленные. Проект доведён до прода: зависимости на uv, Docker, Compose, CI/CD, версионированные релизы и откат.

## Эндпоинты

- `GET /` — приветствие
- `GET /health` — проверка «жив ли сервис»
- `GET /messages` — список сообщений (новые сверху)
- `POST /messages` — добавить сообщение: `{"author": "...", "text": "..."}`

## Быстрый старт

```bash
cp .env.example .env      # задайте свой POSTGRES_PASSWORD
docker compose up --build
```

Приложение: http://localhost:8000. Порт БД наружу не проброшен, данные лежат в volume `pgdata` и переживают `docker compose down` / `up`.

Локально без Docker: `uv sync && uv run uvicorn main:app` (нужен PostgreSQL, параметры в `.env`).

## Конфигурация

Все настройки в `config.py` (pydantic-settings), значения берутся из переменных окружения или `.env`. Секреты в репозиторий не попадают: `.env` в `.gitignore`, образец — `.env.example`, в `compose.yaml` пароль подставляется через `${...}`.

## Разработка

```bash
uvx ruff check . && uvx ruff format --check .
uv run --with pytest --with httpx pytest
```

Тесты не требуют базы: соединение с PostgreSQL подменяется.

## CI/CD и релизы

| Событие | Что происходит |
|---|---|
| push / pull request | Ruff + pytest (job `check`) |
| push в `main`, `check` зелёный | образ публикуется в `ghcr.io/mateo279/guestbook-prod` с тегами `latest` и `sha-…` (job `publish`, `needs: check`) |
| git-тег `vX.Y.Z` | сборка образа с версией `X.Y.Z` и `X.Y`, GitHub Release |

Выпуск релиза:

```bash
git tag v0.2.0
git push origin v0.2.0
```

История изменений — в [CHANGELOG.md](CHANGELOG.md).

## Откат

Запустить предыдущую версию образа — см. [RUNBOOK.md](RUNBOOK.md#откат-на-предыдущую-версию).

## Схема БД и обратная совместимость

Единственная таблица `messages(id, author, text)` создаётся через `CREATE TABLE IF NOT EXISTS`, поэтому повторный запуск безопасен. Изменения схемы делаем только **обратно совместимыми** (подход expand/contract): добавляем новые nullable-колонки или таблицы, но не удаляем и не переименовываем существующие в том же релизе. Так предыдущая версия приложения продолжает работать на новой схеме, и откат образа не требует отката базы данных.

## Эксплуатация

Аварийная инструкция — [RUNBOOK.md](RUNBOOK.md).
