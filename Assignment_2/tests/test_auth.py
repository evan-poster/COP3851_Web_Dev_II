import pytest
from httpx import AsyncClient


class TestSignup:
    """Test user signup functionality"""
    
    async def test_signup_success(self, client: AsyncClient, test_user_data):
        """Test successful user signup"""
        response = await client.post("/api/auth/signup", json=test_user_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == test_user_data["email"]
        assert data["role"] == test_user_data["role"]
        assert "csrf_token" in data
        assert "session_id" in response.cookies
    
    async def test_signup_duplicate_email(self, client: AsyncClient, test_user_data):
        """Test signup with duplicate email fails"""
        # Create first user
        await client.post("/api/auth/signup", json=test_user_data)
        
        # Try to create duplicate
        response = await client.post("/api/auth/signup", json=test_user_data)
        
        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()
    
    async def test_signup_password_too_long(self, client: AsyncClient):
        """Test signup rejects passwords over 72 characters"""
        data = {
            "email": "test@example.com",
            "password": "a" * 73,  # Exceeds bcrypt limit
            "role": "user"
        }
        
        response = await client.post("/api/auth/signup", json=data)
        
        assert response.status_code == 400
        assert "too long" in response.json()["detail"].lower()


class TestLogin:
    """Test user login functionality"""
    
    async def test_login_success(self, client: AsyncClient, test_user_data):
        """Test successful login"""
        # Create user
        await client.post("/api/auth/signup", json=test_user_data)
        
        # Login
        login_data = {
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        }
        response = await client.post("/api/auth/login", json=login_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_user_data["email"]
        assert "csrf_token" in data
        assert "session_id" in response.cookies
    
    async def test_login_invalid_credentials(self, client: AsyncClient, test_user_data):
        """Test login with invalid credentials fails"""
        # Create user
        await client.post("/api/auth/signup", json=test_user_data)
        
        # Try to login with wrong password
        login_data = {
            "email": test_user_data["email"],
            "password": "wrongpassword"
        }
        response = await client.post("/api/auth/login", json=login_data)
        
        assert response.status_code == 401
        assert "invalid credentials" in response.json()["detail"].lower()
    
    async def test_login_nonexistent_user(self, client: AsyncClient):
        """Test login with non-existent user fails"""
        login_data = {
            "email": "nonexistent@example.com",
            "password": "password123"
        }
        response = await client.post("/api/auth/login", json=login_data)
        
        assert response.status_code == 401


class TestLogout:
    """Test user logout functionality"""
    
    async def test_logout_success(self, client: AsyncClient, test_user_data):
        """Test successful logout"""
        # Signup
        signup_response = await client.post("/api/auth/signup", json=test_user_data)
        session_cookie = signup_response.cookies.get("session_id")
        
        # Logout
        response = await client.post("/api/auth/logout")
        
        assert response.status_code == 204
        
        # Verify session is destroyed - /me should fail
        me_response = await client.get("/api/auth/me")
        assert me_response.status_code == 401
    
    async def test_logout_without_session(self, client: AsyncClient):
        """Test logout without session fails"""
        response = await client.post("/api/auth/logout")
        
        assert response.status_code == 401


class TestGetCurrentUser:
    """Test getting current user info"""
    
    async def test_me_authenticated(self, client: AsyncClient, test_user_data):
        """Test /me endpoint with valid session"""
        # Signup
        await client.post("/api/auth/signup", json=test_user_data)
        
        # Get current user
        response = await client.get("/api/auth/me")
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_user_data["email"]
        assert "csrf_token" in data
    
    async def test_me_unauthenticated(self, client: AsyncClient):
        """Test /me endpoint without session fails"""
        response = await client.get("/api/auth/me")
        
        assert response.status_code == 401


class TestChangePassword:
    """Test password change functionality with CSRF protection"""
    
    async def test_change_password_success(self, client: AsyncClient, test_user_data):
        """Test successful password change with valid CSRF token"""
        # Signup
        await client.post("/api/auth/signup", json=test_user_data)
        
        # Get CSRF token
        me_response = await client.get("/api/auth/me")
        csrf_token = me_response.json()["csrf_token"]
        
        # Change password
        change_data = {
            "old_password": test_user_data["password"],
            "new_password": "newpassword123"
        }
        response = await client.post(
            "/api/auth/change-password",
            json=change_data,
            headers={"X-CSRF-Token": csrf_token}
        )
        
        assert response.status_code == 204
        
        # Verify new password works
        await client.post("/api/auth/logout")
        login_response = await client.post("/api/auth/login", json={
            "email": test_user_data["email"],
            "password": "newpassword123"
        })
        assert login_response.status_code == 200
    
    async def test_change_password_missing_csrf(self, client: AsyncClient, test_user_data):
        """Test password change without CSRF token fails"""
        # Signup
        await client.post("/api/auth/signup", json=test_user_data)
        
        # Try to change password without CSRF token
        change_data = {
            "old_password": test_user_data["password"],
            "new_password": "newpassword123"
        }
        response = await client.post("/api/auth/change-password", json=change_data)
        
        assert response.status_code == 403
        assert "csrf" in response.json()["detail"].lower()
    
    async def test_change_password_invalid_csrf(self, client: AsyncClient, test_user_data):
        """Test password change with invalid CSRF token fails"""
        # Signup
        await client.post("/api/auth/signup", json=test_user_data)
        
        # Try to change password with invalid CSRF token
        change_data = {
            "old_password": test_user_data["password"],
            "new_password": "newpassword123"
        }
        response = await client.post(
            "/api/auth/change-password",
            json=change_data,
            headers={"X-CSRF-Token": "invalid-token"}
        )
        
        assert response.status_code == 403
    
    async def test_change_password_wrong_old_password(self, client: AsyncClient, test_user_data):
        """Test password change with wrong old password fails"""
        # Signup
        await client.post("/api/auth/signup", json=test_user_data)
        
        # Get CSRF token
        me_response = await client.get("/api/auth/me")
        csrf_token = me_response.json()["csrf_token"]
        
        # Try to change password with wrong old password
        change_data = {
            "old_password": "wrongpassword",
            "new_password": "newpassword123"
        }
        response = await client.post(
            "/api/auth/change-password",
            json=change_data,
            headers={"X-CSRF-Token": csrf_token}
        )
        
        assert response.status_code == 400
        assert "invalid old password" in response.json()["detail"].lower()


class TestProtectedEndpoints:
    """Test protected endpoints"""
    
    async def test_profile_authenticated(self, client: AsyncClient, test_user_data):
        """Test accessing profile with valid session"""
        # Signup
        await client.post("/api/auth/signup", json=test_user_data)
        
        # Access profile
        response = await client.get("/api/private/profile")
        
        assert response.status_code == 200
        data = response.json()
        assert "user" in data
        assert data["user"]["email"] == test_user_data["email"]
    
    async def test_profile_unauthenticated(self, client: AsyncClient):
        """Test accessing profile without session fails"""
        response = await client.get("/api/private/profile")
        
        assert response.status_code == 401


class TestAdminEndpoints:
    """Test admin-only endpoints"""
    
    async def test_admin_stats_as_admin(self, client: AsyncClient, test_admin_data):
        """Test admin endpoint with admin user"""
        # Signup as admin
        await client.post("/api/auth/signup", json=test_admin_data)
        
        # Access admin stats
        response = await client.get("/api/admin/stats")
        
        assert response.status_code == 200
        data = response.json()
        assert "stats" in data
        assert "total_users" in data["stats"]
    
    async def test_admin_stats_as_regular_user(self, client: AsyncClient, test_user_data):
        """Test admin endpoint with regular user fails"""
        # Signup as regular user
        await client.post("/api/auth/signup", json=test_user_data)
        
        # Try to access admin stats
        response = await client.get("/api/admin/stats")
        
        assert response.status_code == 403
        assert "admin" in response.json()["detail"].lower()
    
    async def test_admin_stats_unauthenticated(self, client: AsyncClient):
        """Test admin endpoint without session fails"""
        response = await client.get("/api/admin/stats")
        
        assert response.status_code == 401