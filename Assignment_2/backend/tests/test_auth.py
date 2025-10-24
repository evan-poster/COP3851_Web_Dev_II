import pytest
from httpx import AsyncClient
from fastapi.testclient import TestClient
import asyncio
from unittest.mock import AsyncMock, patch
from tortoise.contrib.test import finalizer_context, TortoiseTestCase
from fakeredis.aioredis import FakeRedis
from app.main import app, session_manager
from app.models import User, get_password_hash
from app.session import SESSION_TTL

# Use sqlite for tests
TORTOISE_TEST_DB_URL = "sqlite://:memory:"

@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
async def initialize_tests():
    with finalizer_context(TORTOISE_TEST_DB_URL):
        await Tortoise.init(
            db_url=TORTOISE_TEST_DB_URL,
            modules={"models": ["app.models"]}
        )
        await Tortoise.generate_schemas()
        yield
        await Tortoise.close_connections()

@pytest.fixture
async def client(initialize_tests):
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

@pytest.fixture
def mock_redis():
    redis_mock = AsyncMock(spec=FakeRedis)
    with patch('app.session.SessionManager.redis', redis_mock):
        yield redis_mock

@pytest.mark.asyncio
async def test_signup(client: AsyncClient, mock_redis, initialize_tests):
    """
    Test 1: Signup creates user and returns session cookie.
    """
    response = await client.post(
        "/api/auth/signup",
        json={"email": "test@example.com", "password": "testpass123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "user" in data
    assert data["user"]["email"] == "test@example.com"
    assert "csrf_token" in data

    # Verify user created
    user = await User.get_by_email("test@example.com")
    assert user is not None
    assert user.email == "test@example.com"

    # Check cookie
    assert "set-cookie" in response.headers

@pytest.mark.asyncio
async def test_login(client: AsyncClient, mock_redis, initialize_tests):
    """
    Test 2: Login with valid credentials returns session cookie.
    """
    # Create user first
    user = User(email="login@example.com", hashed_password=get_password_hash("loginpass"))
    await user.save()

    response = await client.post(
        "/api/auth/login",
        json={"email": "login@example.com", "password": "loginpass"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "user" in data
    assert "csrf_token" in data

@pytest.mark.asyncio
async def test_login_invalid(client: AsyncClient, mock_redis, initialize_tests):
    """
    Test invalid login.
    """
    response = await client.post(
        "/api/auth/login",
        json={"email": "invalid@example.com", "password": "wrong"}
    )
    assert response.status_code == 401

@pytest.mark.asyncio
async def test_logout(client: AsyncClient, mock_redis, initialize_tests):
    """
    Test 3: Logout destroys session and clears cookie.
    """
    # Login first
    user = User(email="logout@example.com", hashed_password=get_password_hash("logoutpass"))
    await user.save()

    login_resp = await client.post(
        "/api/auth/login",
        json={"email": "logout@example.com", "password": "logoutpass"}
    )
    session_id = login_resp.cookies["session_id"]

    # Logout
    logout_resp = await client.post(
        "/api/auth/logout",
        cookies={"session_id": session_id}
    )
    assert logout_resp.status_code == 200

    # Verify cookie cleared
    assert "set-cookie" in logout_resp.headers
    assert "Max-Age=0" in logout_resp.headers["set-cookie"]

@pytest.mark.asyncio
async def test_csrf_protection(client: AsyncClient, mock_redis, initialize_tests):
    """
    Test 4: Change password rejects invalid CSRF token.
    """
    # Signup
    signup_resp = await client.post(
        "/api/auth/signup",
        json={"email": "csrf@example.com", "password": "csrfpass"}
    )
    session_id = signup_resp.cookies["session_id"]
    csrf_token = signup_resp.json()["csrf_token"]

    # Valid CSRF
    change_resp_valid = await client.post(
        "/api/auth/change-password",
        json={
            "old_password": "csrfpass",
            "new_password": "newpass",
            "csrf_token": csrf_token
        },
        cookies={"session_id": session_id}
    )
    assert change_resp_valid.status_code == 200

    # Invalid CSRF
    change_resp_invalid = await client.post(
        "/api/auth/change-password",
        json={
            "old_password": "csrfpass",
            "new_password": "newpass",
            "csrf_token": "invalid_token"
        },
        cookies={"session_id": session_id}
    )
    assert change_resp_invalid.status_code == 400
    assert "Invalid CSRF token" in change_resp_invalid.json()["detail"]

@pytest.mark.asyncio
async def test_protected_endpoint(client: AsyncClient, mock_redis, initialize_tests):
    """
    Test 5: Protected /me requires auth.
    """
    # Without session
    resp_no_auth = await client.get("/api/auth/me")
    assert resp_no_auth.status_code == 401

    # With session (after login)
    user = User(email="me@example.com", hashed_password=get_password_hash("mepass"))
    await user.save()

    login_resp = await client.post(
        "/api/auth/login",
        json={"email": "me@example.com", "password": "mepass"}
    )
    session_id = login_resp.cookies["session_id"]

    resp_auth = await client.get(
        "/api/auth/me",
        cookies={"session_id": session_id}
    )
    assert resp_auth.status_code == 200
    assert "user" in resp_auth.json()

@pytest.mark.asyncio
async def test_admin_endpoint(client: AsyncClient, mock_redis, initialize_tests):
    """
    Test 6: Admin endpoint requires admin role.
    """
    # Create admin user
    admin_user = User(email="admin@example.com", hashed_password=get_password_hash("adminpass"), role="admin")
    await admin_user.save()

    # Login as admin
    login_resp = await client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "adminpass"}
    )
    session_id = login_resp.cookies["session_id"]

    # Admin access
    resp_admin = await client.get(
        "/api/admin/stats",
        cookies={"session_id": session_id}
    )
    assert resp_admin.status_code == 200
    assert "stats" in resp_admin.json()

    # Create regular user
    regular_user = User(email="user@example.com", hashed_password=get_password_hash("userpass"), role="user")
    await regular_user.save()

    # Login as regular
    regular_login = await client.post(
        "/api/auth/login",
        json={"email": "user@example.com", "password": "userpass"}
    )
    regular_session = regular_login.cookies["session_id"]

    # Regular user denied
    resp_user = await client.get(
        "/api/admin/stats",
        cookies={"session_id": regular_session}
    )
    assert resp_user.status_code == 403