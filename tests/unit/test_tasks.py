import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_session
from app.main import app


@pytest.fixture
def client():
    # SQLite en memoria: rápido, sin Docker. Los de Postgres están en tests/integration
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)

    def override():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = override
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()


def test_crud(client):
    created = client.post("/tasks", json={"title": "Comprar pan"})
    assert created.status_code == 201
    task = created.json()
    assert task == {"id": task["id"], "title": "Comprar pan", "done": False}
    url = f"/tasks/{task['id']}"

    updated = client.put(url, json={"title": "Comprar pan", "done": True})
    assert updated.json()["done"] is True
    assert client.get(url).json() == updated.json()
    assert client.get("/tasks").json() == [updated.json()]

    assert client.delete(url).status_code == 204
    assert client.get("/tasks").json() == []


@pytest.mark.parametrize("method", ["get", "put", "delete"])
def test_missing_task_returns_404(client, method):
    body = {"json": {"title": "x", "done": True}} if method == "put" else {}
    assert client.request(method, "/tasks/99", **body).status_code == 404


def test_empty_title_is_rejected(client):
    assert client.post("/tasks", json={"title": ""}).status_code == 422
