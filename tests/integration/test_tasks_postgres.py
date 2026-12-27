import pytest
from sqlalchemy import inspect, text

pytestmark = pytest.mark.integration


def test_migrations_create_schema(engine):
    inspector = inspect(engine)
    assert "tasks" in inspector.get_table_names()
    with engine.connect() as connection:
        version = connection.execute(text("SELECT version_num FROM alembic_version"))
        assert version.scalar_one()


def test_crud(client):
    task = client.post("/tasks", json={"title": "Comprar pan"}).json()
    assert task == {"id": 1, "title": "Comprar pan", "done": False}

    updated = client.put("/tasks/1", json={"title": "Comprar pan", "done": True})
    assert updated.json()["done"] is True
    assert client.get("/tasks").json() == [updated.json()]

    assert client.delete("/tasks/1").status_code == 204
    assert client.get("/tasks/1").status_code == 404

