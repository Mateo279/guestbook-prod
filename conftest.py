import os

# Тестовые настройки: подставляются до импорта config.py (БД в тестах не нужна)
os.environ.setdefault("POSTGRES_USER", "test")
os.environ.setdefault("POSTGRES_PASSWORD", "test")
os.environ.setdefault("POSTGRES_DB", "test")
