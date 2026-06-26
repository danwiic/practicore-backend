# PractiCore API

Backend API for the PractiCore platform — an internship and practicum management system built with FastAPI.

## Tech Stack

- **Framework:** FastAPI (Python 3.11+)
- **Database:** PostgreSQL with async SQLAlchemy (asyncpg)
- **Migrations:** Alembic
- **Caching & Rate Limiting:** Redis
- **Email:** Resend
- **Auth:** Cookie-based sessions with Redis caching

## Features

- Organization management
- User authentication & role-based access (admin, supervisor, student)
- Internship/practicum lifecycle management
- Daily log submissions
- Document uploads and management
- Evaluation and grading
- Batch management
- Team/membership management
- Notifications
- Invitation system
- Student profiles
- Rate limiting via Redis sliding window
- API key authentication for external services

## Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL
- Redis
- Resend API key (for email)

### Setup

1. Clone the repository:

```bash
git clone <repo-url>
cd practicore-backend
```

2. Create a virtual environment and install dependencies:

```bash
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
```

3. Copy the example environment file and fill in your values:

```bash
cp .env.example .env
```

4. Run database migrations:

```bash
alembic upgrade head
```

5. Start the development server:

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`. API docs (Swagger UI) are available at `/docs` in development mode.

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL async connection string | — |
| `ENVIRONMENT` | `development` or `production` | `development` |
| `SECRET_KEY` | Secret key for session signing | — |
| `API_KEY` | API key for external service auth | `dev-api-key` |
| `RESEND_API_KEY` | Resend API key for email | — |
| `FRONTEND_URL` | Frontend origin for CORS | `http://localhost:3000` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |

## API Endpoints

| Prefix | Module |
|---|---|
| `/api/v1/organizations` | Organization management |
| `/api/v1/users` | User management |
| `/api/v1/internships` | Internship lifecycle |
| `/api/v1/daily-logs` | Daily log submissions |
| `/api/v1/documents` | Document management |
| `/api/v1/evaluations` | Evaluations and grading |
| `/api/v1/members` | Team membership |
| `/api/v1/batches` | Batch management |
| `/api/v1/notifications` | Notifications |
| `/api/v1/invitations` | Invitations |
| `/api/v1/profiles` | Student profiles |
| `/` | Health check & root |
| `/auth/logout` | Session logout |
| `/me` | Current user info |
