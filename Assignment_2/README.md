# Assignment 2: Database & Authentication (FastAPI + Tortoise + Redis)

This project implements a secure authentication system using FastAPI, Tortoise ORM for PostgreSQL, and Redis for session management. It includes user signup/login/logout, CSRF protection, CORS configuration, and role-based access. A simple frontend is provided for testing.

## Setup Instructions

### Prerequisites (System-Wide Dependencies)
- **PostgreSQL**: Install and set up a database (e.g., `createdb assignment2`). User must handle installation and configuration.
- **Redis**: Install and run a Redis server (e.g., `redis-server`). User must handle installation and startup.
- **Bun**: For frontend, install Bun (https://bun.sh/).

### Project Setup
1. Copy and configure environment variables in the root:
   ```
   cd dev/Assignment_2
   cp .env.example .env
   ```
   Edit `.env` with your values:
   - `DATABASE_URL=postgresql://user:password@localhost:5432/assignment2`
   - `REDIS_URL=redis://localhost:6379`
   - `SECRET_KEY=generate-a-strong-secret-key (e.g., using openssl rand -hex 32)`
   - `ALLOWED_ORIGINS=http://localhost:3000`

2. **Backend Launch** (from root):
   ```
   cd backend
   chmod +x run.sh
   ./run.sh
   ```
   This syncs uv dependencies, runs migrations, and starts the FastAPI server on `http://localhost:8000`. Access docs at `http://localhost:8000/docs`.

3. **Frontend Launch** (from root, in a new terminal):
   ```
   cd frontend
   chmod +x run.sh
   ./run.sh
   ```
   This installs bun dependencies and starts a live server on `http://localhost:3000`. The frontend includes forms for testing auth endpoints.

4. Run tests (backend):
   ```
   cd backend
   pytest tests/ -v
   ```
   Tests use in-memory SQLite for Tortoise and `fakeredis` for Redis simulation. All 6+ tests cover signup, login, logout, CSRF, protected endpoints, and admin access.

### Frontend Integration Notes
- CORS is configured for `http://localhost:3000` with credentials enabled.
- The frontend uses `fetch(..., credentials: 'include')` to send cookies.
- Cookies are HTTPOnly and SameSite=lax for security.
- Test the API with the provided HTML/JS forms (signup, login, logout, change password with CSRF, profile, admin stats).

## Security Writeup

CSRF tokens are generated using `secrets.token_urlsafe(32)` for unpredictability and added to the session's `csrf_tokens` list in Redis upon session creation or request. They are stored server-side per session and validated by checking presence in the list before removal (rotation) to prevent reuse. This one-time-use approach mitigates replay attacks, with new tokens issued post-validation for ongoing protection on state-changing endpoints like change-password.

Sessions are stored server-side in Redis (authoritative store) to avoid client-side token vulnerabilities like XSS exposure, enabling secure features like TTL rotation (7 days) and multi-session invalidation on password changes. CORS is configured with `allow_credentials=True` and restricted origins to prevent unauthorized cross-site requests, distinguishing from token-based auth by relying on HTTPOnly cookies for implicit authentication without exposing secrets to JavaScript.