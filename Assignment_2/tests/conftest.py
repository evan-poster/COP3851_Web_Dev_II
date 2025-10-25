import pytest
import pytest_asyncio
from fakeredis import aioredis as fakeredis
from httpx import ASGITransport, AsyncClient
from tortoise.contrib.test import finalizer, initializer

from app.main import app
from app.services.session import SessionManager


@pytest_asyncio.fixture(scope="function")
async def client():
    """
    Create test client with in-memory database and fake Redis.
    
    Each test gets a fresh database and Redis instance.
    """
    # Initialize Tortoise with SQLite in-memory database
    initializer(
        modules={"models": ["app.models.user"]},
        db_url="sqlite://:memory:",
        app_label="models"
    )
    
    # Create fake Redis client
    fake_redis = await fakeredis.FakeRedis.create()
    
    # Replace session manager with test version
    app.state.session_manager = SessionManager(fake_redis)
    
    # Create test client
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    
    # Cleanup
    await fake_redis.close()
    await finalizer()


@pytest.fixture
def test_user_data():
    """Sample user data for tests"""
    return {
        "email": "test@example.com",
        "password": "testpassword123",
        "role": "user"
    }


@pytest.fixture
def test_admin_data():
    """Sample admin user data for tests"""
    return {
        "email": "admin@example.com",
        "password": "adminpassword123",
        "role": "admin"
    }