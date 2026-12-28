<<<<<<< HEAD
# THIRAL Backend

Backend API foundation for THIRAL, a platform for manufacturing collaboration, talent opportunities, mentorship, and research connections. This repository currently contains the backend only; a frontend can be added later as a separate application.

## Stack

- Python 3.11+
- FastAPI and Pydantic
- SQLAlchemy 2
- PostgreSQL (SQLite is the default for local development)
- JWT access tokens and Argon2 password hashing

## Run locally

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

The API is available at `http://127.0.0.1:8000`; interactive API docs are at `/docs`. The development database defaults to `backend/thiral.db`. Set `DATABASE_URL` in `.env` to a PostgreSQL SQLAlchemy URL to use PostgreSQL.

## API foundation

All application routes use `/api/v1`.

- `GET /health` — service and database health
- `POST /api/v1/auth/register` — create an account
- `POST /api/v1/auth/login` — obtain a bearer access token
- `GET /api/v1/users/me` — get the authenticated account
- `PATCH /api/v1/users/me` — update the authenticated account profile

Supported account roles: `industry`, `technical_company`, `professional`, `student`, `mentor`, and `admin`. Registration cannot create an admin account.

## Configuration

See `backend/.env.example`. Set a unique `JWT_SECRET_KEY` before deployment. Set `CORS_ORIGINS` to the exact frontend origins when a frontend is added. Production deployments should use PostgreSQL, HTTPS, managed secrets, and schema migrations.

## Backend modules

The backend is organized as a modular monolith under `backend/app`: authentication and profiles, companies and services, industrial requirements, connections, jobs and internships with applications, mentorship, matching, notifications, and admin user management. Role and resource ownership checks are applied to protected operations.
=======
# THIRAL
>>>>>>> origin/main
