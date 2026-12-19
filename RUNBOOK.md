# RUNBOOK — аварийная инструкция

Сервис: гостевая книга (FastAPI) + PostgreSQL. Образ: `ghcr.io/mateo279/guestbook-prod`.

## 1. Сервис жив?

```bash
docker compose ps                    # app и db должны быть Up, db — healthy
curl localhost:8000/health           # {"status":"ok"}
```

## 2. Посмотреть логи

```bash
docker compose logs --tail 100 app
docker compose logs --tail 100 db
```

## 3. Перезапуск

```bash
docker compose restart app
```

Полный перезапуск (данные сохраняются в volume `pgdata`):

```bash
docker compose down && docker compose up -d
```

> Не использовать `docker compose down -v`: флаг `-v` удаляет volume с данными.

## 4. Откат на предыдущую версию

Когда нужен: после выката новой версии (тег `vX.Y.Z`) сервис работает неправильно.

1. Найти предыдущую версию: вкладка **Packages** репозитория или [CHANGELOG.md](CHANGELOG.md), например `0.1.0`.
2. В файле `.env` указать образ нужной версии (имя владельца — в нижнем регистре):
   ```
   APP_IMAGE=ghcr.io/mateo279/guestbook-prod:0.1.0
   ```
3. Скачать образ и перезапустить только приложение:
   ```bash
   docker compose pull app
   docker compose up -d --no-build app
   ```
4. Проверить: `curl localhost:8000/` отвечает приветствием старой версии, `curl localhost:8000/messages` отдаёт данные.

Данные при откате не теряются: схема БД меняется только обратно совместимо (см. README).

Вернуться на новую версию: поменять тег в `APP_IMAGE` на нужный (например `0.2.0`) и повторить шаги 3–4.

Если образ не скачивается (пакет приватный): `docker login ghcr.io` с токеном GitHub (право `read:packages`).

## 5. База данных недоступна

1. `docker compose ps` — `db` в статусе `healthy`?
2. `docker compose logs db` — ошибки запуска, нехватка места.
3. `docker compose restart db`, затем `docker compose restart app`.

## 6. Резервная копия и восстановление

```bash
docker compose exec db sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' > backup.sql
cat backup.sql | docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB"'
```

## 7. Забыт или утёк пароль БД

Сменить `POSTGRES_PASSWORD` в `.env`. Для уже созданной БД пароль внутри PostgreSQL также нужно сменить:

```bash
docker compose exec db psql -U guestbook -c "ALTER USER guestbook PASSWORD 'новый-пароль';"
docker compose up -d
```

## Контакты

Владелец репозитория: Mateo279 (GitHub).
