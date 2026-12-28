# THIRAL Backend

FastAPI backend for the THIRAL manufacturing collaboration platform. The frontend can be developed separately later.

## Run locally

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for interactive API documentation. Local development uses SQLite by default. Set `DATABASE_URL` in `.env` to a PostgreSQL SQLAlchemy URL to use PostgreSQL.

## Implemented modules

- Accounts: registration, login, bearer tokens, role based access, and current profile management.
- Companies and services: company profiles, service listings, filtering, and owner controlled edits.
- Requirements and matching: industry requirements and skill, industry, and location based service recommendations.
- Connections: request, accept, reject, and user scoped connection lists.
- Jobs and internships: listings, applications, application status updates, and applicant notifications.
- Mentorship: mentor profiles and request, accept, and reject workflow.
- Notifications: list, unread filter, and mark read.
- Admin: account search and role or active status management.

All business routes use `/api/v1`. See the root README for stack and architecture notes.
