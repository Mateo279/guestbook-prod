import pytest
from fastapi.testclient import TestClient

import main


class FakeResult:
    def __init__(self, rows):
        self._rows = rows

    def fetchall(self):
        return self._rows


class FakeConnection:
    """Подмена соединения с PostgreSQL: хранит сообщения в списке."""

    def __init__(self, store):
        self.store = store

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, query, params=None):
        if query.startswith("INSERT"):
            self.store.append(params)
            return FakeResult([])
        if query.startswith("SELECT"):
            return FakeResult(list(reversed(self.store)))
        return FakeResult([])


@pytest.fixture
def client(monkeypatch):
    store = []
    monkeypatch.setattr(main, "connect", lambda: FakeConnection(store))
    # Без `with` lifespan (создание таблицы) не запускается — БД не нужна
    return TestClient(main.app)


def test_index_returns_greeting(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": main.settings.greeting}


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_messages_empty(client):
    assert client.get("/messages").json() == []


def test_add_and_list_messages_newest_first(client):
    client.post("/messages", json={"author": "a", "text": "first"})
    client.post("/messages", json={"author": "b", "text": "second"})

    response = client.get("/messages")

    assert response.status_code == 200
    assert response.json() == [
        {"author": "b", "text": "second"},
        {"author": "a", "text": "first"},
    ]


def test_add_message_validation(client):
    response = client.post("/messages", json={"author": "a"})
    assert response.status_code == 422
