# Audino Backend (FastAPI + PostgreSQL)

FastAPI backend for Audino, storing users and items in local PostgreSQL with JWT email/password authentication.

## Prerequisites

- PostgreSQL 16 running locally on port `5432`
- Database `audino` created (`createdb audino`)

## Setup & Run

```bash
cp .env.example .env # update DATABASE_URL and JWT_SECRET_KEY if needed
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Endpoints

- `GET /` — API metadata
- `GET /health` — Health check (verifies PostgreSQL connectivity)
- `POST /auth/register` — Register with email, password, optional full name (returns access & refresh JWTs)
- `POST /auth/login` — Sign in with email and password (returns access & refresh JWTs)
- `POST /auth/refresh` — Rotate refresh JWT and issue a new access/refresh token pair
- `POST /auth/logout` — Revoke a refresh JWT
- `GET /auth/me` — Get currently authenticated user
- `GET /items` — List authenticated user's items (newest first)
- `POST /items` — Create a new item
- `GET /items/{item_id}` — Get a single item
- `PATCH /items/{item_id}` / `PUT /items/{item_id}` — Update an item
- `DELETE /items/{item_id}` — Delete an item
- `DELETE /items` — Delete all authenticated user's items
- `GET /docs` — Swagger UI
