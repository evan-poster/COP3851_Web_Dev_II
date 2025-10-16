import pytest
from fastapi.testclient import TestClient
from tortoise.contrib.test import finalizer, initializer
from backend.config import app
from backend.redis import RedisAdapter
from backend.session import SessionManager


@pytest.fixture(scope="session")
def generate_schemas():
    initializer(
        ["backend.app.models.user", "backend.app.models.post"],
        db_url="sqlite://:memory:",
    )
    yield
    finalizer()


@pytest.fixture(scope="module")
def client(generate_schemas):
    # Mock Redis for tests
    redis_mock = RedisAdapter()
    app.state.kv_store = redis_mock
    app.state.session_manager = SessionManager(redis_mock)
    return TestClient(app)


@pytest.fixture
def redis_mock(client):
    return client.app.state.kv_store