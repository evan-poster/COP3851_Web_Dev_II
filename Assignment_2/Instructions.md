# In-Class Assignment 2 — Database & Authentication (Tortoise + Redis + CSRF + CORS + Sessions)

**Estimated class time:** 2–3 hours  
**Language / Stack:** Python, FastAPI, Tortoise ORM (Postgres), aioredis, passlib (bcrypt), httpx/pytest for tests  

---

## Goals & Learning Objectives

- Implement secure user authentication with password hashing and role/tiers.  
- Manage sessions server-side in Redis and wire them into FastAPI using lifespan and dependencies.  
- Protect form endpoints from CSRF using per-session tokens.  
- Configure CORS correctly for a front-end host.  
- Use Tortoise ORM patterns and migrations (basic).  
- Write automated tests that exercise signup/login/logout and CSRF protections.  

---

## Required Features (Must Implement)

### **User Model (Tortoise)**

**Fields:**
- `id` (UUID)  
- `email` (unique)  
- `hashed_password`  
- `is_active` (bool)  
- `role` (enum: `user`, `admin`)  
- `created_at`, `updated_at`  

**Notes:**
- Passwords must be hashed using **bcrypt (passlib)**.  
- Enforce bcrypt’s **72-byte limit**: truncate or reject overly long passwords.

---

### **Session Management (Redis)**

- Use Redis as the **authoritative session store**.  
- Each session object should contain:  
  - `session_id`  
  - `user_id` (nullable)  
  - `created_at`  
  - `last_seen_at`  
  - `csrf_tokens` (list or set)  

**Implementation Requirements:**
- Create a `SessionManager` or `KVStore` class provided via FastAPI dependency (initialized in lifespan).  
- Store sessions as JSON in Redis with a **TTL (e.g., 7 days)**.  
- Optionally, **rotate TTL on activity**.

---

### **CSRF Protection**

- Generate **unpredictable per-session CSRF tokens**.  
- Store tokens in `session.csrf_tokens`.  
- When validating, accept only tokens present in session, then optionally **rotate** (remove after use).  
- Provide a utility to inject CSRF tokens into templates or JSON responses.

---

### **CORS Configuration**

- Restrict allowed origins to `http://localhost:3000` (or a config value).  
- Allow credentials (cookies) when appropriate.  
- Explain the difference between:
  - **Cookie + CORS credentials**
  - **Token-based auth**

---

### **Auth Endpoints**

| Endpoint | Method | Description |
|-----------|---------|-------------|
| `/api/auth/signup` | `POST` | Accepts email/password, creates user, sets session cookie (HTTPOnly, Secure in prod). |
| `/api/auth/login` | `POST` | Validates credentials, creates session, sets cookie. |
| `/api/auth/logout` | `POST` | Requires valid session, deletes session from Redis, clears cookie. |
| `/api/auth/me` | `GET` | Returns current user info (protected). |
| `/api/auth/change-password` | `POST` | Requires valid CSRF token + old/new passwords; updates hash and invalidates other sessions. |

---

### **Protected Resources**

| Endpoint | Access | Description |
|-----------|---------|-------------|
| `/api/private/profile` | Authenticated users | Returns protected content. |
| `/api/admin/stats` | Admin only | Dummy admin-only content (require `role == "admin"`). |

---

### **Middleware / Dependencies**

- Middleware (or dependency) loads session from cookie into `request.state.session`.  
- `require_auth` dependency → raises `HTTPException(401)` if no session user.  
- `require_role("admin")` dependency → enforces admin role checks.  

---

### **Tests**

Use **pytest + httpx.AsyncClient** to test against `app=app` or a test server with Redis.

**Test cases must include:**
1. Signup → returns session cookie; `/me` returns correct user.  
2. Login → returns session cookie.  
3. CSRF-protected endpoint rejects missing/invalid token.  
4. Logout → destroys session (`/me` returns 401 afterward).  
5. Optional: change password + admin-only route.

---

## Required Deliverables

- Working **FastAPI project** in a git repo.  
- `README.md` explaining setup (Postgres, Redis, migrations, how to run tests).  
- ≥6 automated tests covering:
  - Signup  
  - Login  
  - Logout  
  - CSRF-protected change password  
  - Protected endpoint  
  - Role-based admin endpoint  
- Short writeup (2 paragraphs):
  - How CSRF tokens are generated, stored, and rotated.  
  - Why sessions are server-side and how CORS is configured.  

---

## Grading Rubric (100 pts)

| Category | Description | Points |
|-----------|-------------|--------|
| **User Model & DB Integration** | Correct implementation of User model and working Tortoise ORM setup | **15** |
| **Session Manager & Redis Persistence** | Session creation, retrieval, and storage correctly implemented with Redis | **20** |
| **Authentication Endpoints** | Functional `/signup`, `/login`, `/logout`, and `/me` endpoints | **15** |
| **CSRF Protection** | Valid CSRF handling on at least one state-changing endpoint | **15** |
| **CORS & Secure Cookies** | Proper CORS configuration and safe cookie usage (`HttpOnly`, `SameSite`, etc.) | **10** |
| **Automated Tests** | ≥6 passing tests covering auth/session logic | **15** |
| **Documentation & Writeup** | Clear README and security explanation | **10** |
| **Total** |  | **100** |

---

## Hints & Gotchas

- **bcrypt 72-byte limit:** bcrypt truncates after 72 bytes — reject or truncate long passwords and document it.  
- **Cookies & CORS:**  
  - Frontend (e.g. `localhost:3000`) → must call `fetch(..., credentials: "include")`.  
  - Server must set `Access-Control-Allow-Credentials: true`.  
  - Cookies must be `HttpOnly` and `SameSite=lax` (or `none` with `Secure` for HTTPS).  
- **Session TTL:** Set reasonable TTL (e.g. 7 days). For sensitive ops, reauth or require password confirmation.  
- **Testing Redis:** Use `fakeredis` for unit tests or run a real Redis instance in CI. Document your choice.  
- **Tortoise in Tests:** Use SQLite memory DB (`sqlite://:memory:`) for fast runs, or a test Postgres DB.  
- **Lifespan Usage:** Create Redis and SessionManager in FastAPI lifespan; inject via dependency (avoid globals).  

---

## Optional Extensions (Extra Credit / Challenge)

- Implement “Remember me” vs “Session-only” logic.  
- Track per-device metadata (user agent, IP) + session listing/revoke.  
- Add Redis-based rate limiting for auth endpoints.  

---

### Key Endpoints Summary

```
POST /api/auth/signup          # Create user + session cookie
POST /api/auth/login           # Login + session cookie
GET  /api/auth/me              # Get current user
POST /api/auth/logout          # Logout (destroy session)
POST /api/auth/change-password # CSRF protected
GET  /api/private/profile      # Protected by session
GET  /api/admin/stats          # Role-based admin-only
```

---

### Tests & README

Include:
- Full test suite for authentication + CSRF logic  
- Clear README.md with setup steps, environment info, and run instructions  
