# Changelog

Формат — [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/), версии — [SemVer](https://semver.org/lang/ru/).

## [0.2.0] - 2026-12-20

### Changed
- Приветствие на `GET /` теперь с пометкой версии (`v2`). Схема БД не менялась.

## [0.1.0] - 2026-12-20

### Added
- Зависимости на uv (`pyproject.toml`, `uv.lock`), версия Python закреплена.
- `Dockerfile`, `.dockerignore`, `compose.yaml` (приложение + PostgreSQL, healthcheck, volume).
- Конфигурация через pydantic-settings, секреты в `.env`.
- CI: Ruff и pytest на каждый push и pull request.
- CD: публикация образа в ghcr.io из `main` после зелёного CI.
- Релизы по git-тегу `vX.Y.Z`, README и RUNBOOK.
