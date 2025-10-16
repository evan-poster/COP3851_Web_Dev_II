import pytest
from fastapi.testclient import TestClient
from backend.app.models import User


@pytest.mark.asyncio
async def test_signup_success(client: TestClient):
    response = client.post(
        "/auth/signup",
        data={
            "fname": "John",
            "lname": "Doe",
            "username": "johndoe",
            "email": "john@example.com",
            "password": "password123",
            "password_confirmation": "password123",
        },
    )
    assert response.status_code == 200
    assert "User created successfully" in response.json()["msg"]

    # Check user created
    user = await User.get(email="john@example.com")
    assert user.username == "johndoe"


@pytest.mark.asyncio
async def test_signup_password_mismatch(client: TestClient):
    response = client.post(
        "/auth/signup",
        data={
            "fname": "John",
            "lname": "Doe",
            "username": "johndoe",
            "email": "john@example.com",
            "password": "password123",
            "password_confirmation": "different",
        },
    )
    assert response.status_code == 400
    assert "Passwords do not match" in response.json()["error"]


@pytest.mark.asyncio
async def test_signup_duplicate_email(client: TestClient):
    # First signup
    client.post(
        "/auth/signup",
        data={
            "fname": "John",
            "lname": "Doe",
            "username": "johndoe",
            "email": "john@example.com",
            "password": "password123",
            "password_confirmation": "password123",
        },
    )

    # Second with same email
    response = client.post(
        "/auth/signup",
        data={
            "fname": "Jane",
            "lname": "Doe",
            "username": "janedoe",
            "email": "john@example.com",
            "password": "password123",
            "password_confirmation": "password123",
        },
    )
    assert response.status_code == 400
    assert "Username or email already exists" in response.json()["error"]


@pytest.mark.asyncio
async def test_login_success(client: TestClient):
    # Signup first
    signup_response = client.post(
        "/auth/signup",
        data={
            "fname": "John",
            "lname": "Doe",
            "username": "johndoe",
            "email": "john@example.com",
            "password": "password123",
            "password_confirmation": "password123",
        },
    )

    # Login
    response = client.post(
        "/auth/login",
        data={"email": "john@example.com", "password": "password123"},
    )
    assert response.status_code == 200
    user_data = response.json()["user"]
    assert user_data["username"] == "johndoe"
    assert "sid" in response.cookies


@pytest.mark.asyncio
async def test_login_invalid_credentials(client: TestClient):
    response = client.post(
        "/auth/login",
        data={"email": "nonexistent@example.com", "password": "wrong"},
    )
    assert response.status_code == 401
    assert "Invalid credentials" in response.json()["error"]


@pytest.mark.asyncio
async def test_logout(client: TestClient):
    # Login first
    login_response = client.post(
        "/auth/login",
        data={"email": "john@example.com", "password": "password123"},
    )
    sid = login_response.cookies.get("sid")

    # Logout
    response = client.post("/auth/logout")
    assert response.status_code == 200
    assert "sid" not in response.cookies


@pytest.mark.asyncio
async def test_me_authenticated(client: TestClient):
    # Login
    client.post(
        "/auth/login",
        data={"email": "john@example.com", "password": "password123"},
    )

    response = client.get("/auth/me")
    assert response.status_code == 200
    user_data = response.json()
    assert user_data["username"] == "johndoe"


@pytest.mark.asyncio
async def test_me_unauthenticated(client: TestClient):
    response = client.get("/auth/me")
    assert response.status_code == 401