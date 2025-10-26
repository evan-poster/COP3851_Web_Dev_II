# FastAPI Authentication System

A secure authentication system built with FastAPI, Tortoise ORM, Redis sessions, and CSRF protection, featuring a React frontend with Tailwind CSS.

## Features

- ✅ **Secure User Authentication** with bcrypt password hashing
- ✅ **Server-side Session Management** using Redis
- ✅ **CSRF Protection** with per-session token rotation
- ✅ **Role-based Access Control** (User/Admin roles)
- ✅ **CORS Configuration** for frontend-backend communication
- ✅ **Comprehensive Test Suite** with pytest
- ✅ **React Frontend** with TypeScript and Tailwind CSS

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **Tortoise ORM** - Async ORM with PostgreSQL
- **Redis** - Session storage
- **Passlib (bcrypt)** - Password hashing
- **Pydantic Settings** - Configuration management

### Frontend
- **React 19** with TypeScript
- **Vite** - Build tool
- **React Router** - Client-side routing
- **Tailwind CSS** - Styling
- **Bun** - Package manager

## Prerequisites

- Python 3.11+
- PostgreSQL (running via Docker/Supabase)
- Redis (running via Docker)
- Bun (for frontend)
- uv (for Python dependencies)

## Setup Instructions

### 1. Clone and Setup Environment

```bash
# Clone the repository
git clone <repository-url>
cd Assignment_2

# Create .env file from example
cp .env.example .env
```

### 2. Configure Environment Variables

Edit `.env` with your database and Redis connection details:

**Important:** Tortoise ORM uses `postgres://` not `postgresql://` for the database URL scheme.

```env
# Database (Supabase PostgreSQL)
# Note: Use 'postgres://' not 'postgresql://'
DATABASE_URL=postgres://user:password@host:port/database

# Redis
REDIS_URL=redis://localhost:6379/0

# Security
SECRET_KEY=your-secret-key-here
SESSION_TTL_SECONDS=604800

# CORS
ALLOWED_ORIGINS=http://localhost:3000

# Environment
ENVIRONMENT=development
```

### 3. Install Backend Dependencies

```bash
# Install production dependencies
uv pip install fastapi uvicorn[standard] tortoise-orm[asyncpg] redis bcrypt python-dotenv pydantic-settings python-multipart

# Install test dependencies
uv pip install pytest pytest-asyncio httpx fakeredis
```

**Note:** We use `bcrypt` directly instead of `passlib[bcrypt]` for better control over the 72-byte limit.

### 4. Install Frontend Dependencies

```bash
cd frontend
bun install
```

### 5. Run the Application

#### Start Backend (Terminal 1)

```bash
# From project root
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`
- API Documentation: `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/health`

#### Start Frontend (Terminal 2)

```bash
# From frontend directory
cd frontend
bun run dev
```

The frontend will be available at `http://localhost:3000`

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_auth.py

# Run with verbose output
pytest -v
```

### Test Coverage

The test suite includes:
1. ✅ User signup with session creation
2. ✅ User login with credential validation
3. ✅ User logout with session destruction
4. ✅ Protected endpoint access control
5. ✅ CSRF-protected password change
6. ✅ Admin-only endpoint role checking

## API Endpoints

### Authentication Endpoints

| Endpoint | Method | Description | Auth Required | CSRF Required |
|----------|--------|-------------|---------------|---------------|
| `/api/auth/signup` | POST | Create user account | No | No |
| `/api/auth/login` | POST | Login user | No | No |
| `/api/auth/logout` | POST | Logout user | Yes | No |
| `/api/auth/me` | GET | Get current user | Yes | No |
| `/api/auth/change-password` | POST | Change password | Yes | Yes |

### Protected Endpoints

| Endpoint | Method | Description | Access Level |
|----------|--------|-------------|--------------|
| `/api/private/profile` | GET | User profile | Authenticated users |
| `/api/admin/stats` | GET | Admin statistics | Admin only |

## Security Implementation

### Password Security

**bcrypt Hashing with 72-byte Limit**

Passwords are hashed using bcrypt, which has a 72-byte input limit. Our implementation:

1. **Truncation**: Passwords longer than 72 characters are truncated before hashing
2. **Validation**: The signup endpoint rejects passwords exceeding 72 characters
3. **Consistent Handling**: Both hashing and verification use the same truncation logic

```python
# From app/utils/security.py
MAX_PASSWORD_LENGTH = 72

def hash_password(password: str) -> str:
    truncated = password[:MAX_PASSWORD_LENGTH]
    return pwd_context.hash(truncated)
```

**Why this matters**: bcrypt silently truncates passwords after 72 bytes, which could lead to security issues if not handled explicitly. Our implementation makes this behavior explicit and documented.

### Session Management

**Server-side Sessions in Redis**

Sessions are stored server-side in Redis, not in cookies. This provides several security benefits:

1. **Session Data Integrity**: Session data cannot be tampered with by the client
2. **Secure Storage**: Sensitive data (user_id, CSRF tokens) never leaves the server
3. **Automatic Expiration**: Redis TTL ensures sessions expire after 7 days
4. **Activity-based Rotation**: TTL is refreshed on each request

**Session Structure**:
```json
{
  "session_id": "uuid-v4",
  "user_id": "uuid-v4",
  "created_at": "ISO-8601 timestamp",
  "last_seen_at": "ISO-8601 timestamp",
  "csrf_tokens": ["token1", "token2"]
}
```

**Cookie Configuration**:
- `HttpOnly`: Prevents JavaScript access (XSS protection)
- `SameSite=Lax`: CSRF protection for most requests
- `Secure`: HTTPS-only in production
- `Max-Age`: 7 days (matches session TTL)

### CSRF Protection

**Per-session Token Generation and Rotation**

CSRF tokens are:

1. **Generated**: Using cryptographically secure random bytes (`secrets.token_hex(32)`)
2. **Stored**: In the session object in Redis (server-side)
3. **Validated**: Using constant-time comparison to prevent timing attacks
4. **Rotated**: Removed after use and replaced with new tokens

**Implementation Flow**:

1. User logs in → Session created with initial CSRF token
2. User requests `/api/auth/me` → New CSRF token generated and returned
3. User submits password change → CSRF token validated from `X-CSRF-Token` header
4. After validation → Used token removed, new token generated

**Why rotation matters**: Token rotation limits the window of opportunity for CSRF attacks. Even if a token is compromised, it becomes invalid after a single use.

### CORS Configuration

**Credential-based Authentication**

Our CORS setup allows the frontend to send cookies:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,  # Required for cookies
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "X-CSRF-Token"],
)
```

**Frontend Configuration**:
```typescript
fetch(url, {
    credentials: 'include',  // Send cookies with requests
    // ...
})
```

**Cookie vs Token Authentication**:

| Aspect | Cookie-based (Our Approach) | Token-based (JWT) |
|--------|----------------------------|-------------------|
| Storage | HttpOnly cookie | localStorage/sessionStorage |
| XSS Risk | Protected (HttpOnly) | Vulnerable |
| CSRF Risk | Requires protection | Not vulnerable |
| Server State | Required (Redis) | Stateless |
| Revocation | Immediate | Requires blacklist |

We chose cookie-based authentication because:
- Better XSS protection with HttpOnly cookies
- Easier session revocation (delete from Redis)
- Natural expiration with Redis TTL

## Project Structure

```
Assignment_2/
├── app/                      # Backend application
│   ├── main.py              # FastAPI app with lifespan
│   ├── config.py            # Environment configuration
│   ├── models/              # Tortoise ORM models
│   │   └── user.py          # User model
│   ├── services/            # Business logic
│   │   └── session.py       # SessionManager
│   ├── utils/               # Utilities
│   │   ├── csrf.py          # CSRF token handling
│   │   └── security.py      # Password hashing
│   ├── middleware/          # Custom middleware
│   │   └── session.py       # Session loading
│   ├── dependencies/        # FastAPI dependencies
│   │   └── auth.py          # Auth dependencies
│   └── routers/             # API routes
│       ├── auth.py          # Auth endpoints
│       └── protected.py     # Protected endpoints
├── frontend/                # React frontend
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── contexts/        # React contexts
│   │   ├── lib/             # API client
│   │   └── pages/           # Page components
│   └── package.json
├── tests/                   # Test suite
│   ├── conftest.py          # Pytest fixtures
│   └── test_auth.py         # Auth tests
├── .env.example             # Environment template
├── pyproject.toml           # Python dependencies
└── README.md                # This file
```

## Development Notes

### Database Migrations

Tortoise ORM is configured with `generate_schemas=True` in development, which automatically creates tables. For production, use Aerich for migrations:

```bash
# Initialize Aerich
aerich init -t app.config.TORTOISE_ORM

# Create migration
aerich migrate

# Apply migration
aerich upgrade
```

### Testing with fakeredis

Tests use `fakeredis` for Redis operations, providing:
- Fast in-memory Redis simulation
- No external dependencies for testing
- Isolated test environment

### Frontend Development

The frontend uses:
- **Vite** for fast HMR and builds
- **TypeScript** for type safety
- **Tailwind CSS** for styling
- **React Router** for navigation

## Troubleshooting

### Backend Issues

**Database Connection Error**:
- Verify PostgreSQL is running
- Check `DATABASE_URL` in `.env`
- Ensure database exists

**Redis Connection Error**:
- Verify Redis is running: `redis-cli ping`
- Check `REDIS_URL` in `.env`

### Frontend Issues

**CORS Errors**:
- Ensure backend is running on port 8000
- Check `ALLOWED_ORIGINS` in backend `.env`
- Verify `credentials: 'include'` in fetch calls

**Build Errors**:
- Clear node_modules: `rm -rf node_modules && bun install`
- Check TypeScript errors: `bun run build`

## License

This project is for educational purposes.

## Contributors

Developed as part of COP3851 Web Development II coursework.