# Backend API Documentation

## Setup

### System Dependencies
- Install PostgreSQL and Redis on your system.
  - For Ubuntu/Debian: `sudo apt install postgresql redis-server`
  - For macOS: `brew install postgresql redis`
  - For Windows: Download from official sites.

### Database Configuration
- Create a PostgreSQL database named `keiser` (or update `DATABASE_URL` in `config.py`).
- Set environment variables if needed:
  - `DATABASE_URL=postgres://postgres:postgres@localhost:5432/keiser`
  - `REDIS_URL=redis://localhost:6379/0`

### Python Dependencies
- Use `uv` for dependency management.
- Run `cd backend && uv sync` to install all dependencies.

### Migration
- The app uses Tortoise ORM with auto-schema generation on startup.
- Run the app once to create tables: `uvicorn main:app --reload`

## Running the Backend
- Development server: `cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000`
- Production: Use `uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4`

## Testing
- Run tests: `cd backend && pytest`
- Run specific test file: `pytest tests/test_auth.py`
- With coverage: `pytest --cov=app --cov-report=html`

## API Endpoints

### Authentication
- **POST /auth/signup**: Create new user.
  - Form data: `fname`, `lname`, `username`, `email`, `password`, `password_confirmation`
  - Example: `curl -X POST "http://localhost:8000/auth/signup" -F "fname=John" -F "lname=Doe" -F "username=johndoe" -F "email=john@example.com" -F "password=password123" -F "password_confirmation=password123"`

- **POST /auth/login**: Authenticate user.
  - Form data: `email`, `password`
  - Example: `curl -X POST "http://localhost:8000/auth/login" -F "email=john@example.com" -F "password=password123"`

- **POST /auth/logout**: Logout user (clears session cookie).
  - Example: `curl -X POST "http://localhost:8000/auth/logout" -b "sid=your_session_id"`

- **GET /auth/me**: Get current user info (requires session cookie).
  - Example: `curl "http://localhost:8000/auth/me" -b "sid=your_session_id"`

- **POST /auth/change-password**: Change password (requires authentication).
  - Form data: `old_password`, `new_password`, `new_password_confirmation`
  - Example: `curl -X POST "http://localhost:8000/auth/change-password" -F "old_password=oldpass" -F "new_password=newpass" -F "new_password_confirmation=newpass" -b "sid=your_session_id"`

### Protected Routes
- **GET /api/private/profile**: Get user profile (requires authentication).
  - Example: `curl "http://localhost:8000/api/private/profile" -b "sid=your_session_id"`

- **GET /api/admin/stats**: Basic stats (requires authentication, no real admin check).
  - Example: `curl "http://localhost:8000/api/admin/stats" -b "sid=your_session_id"`

### CORS
- Configured for frontend at `http://localhost:5173`.

## Notes
- Sessions stored in Redis with 7-day TTL.
- Passwords hashed with bcrypt.
- Use HTTPOnly cookies for sessions.
- For production, set `secure=True` on cookies and use HTTPS.