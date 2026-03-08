# Task & Habit Tracker API

A RESTful API built with **Python** and **FastAPI** for managing personal tasks and habits. The API supports user authentication via JWT, full CRUD operations on tasks and habits, daily habit tracking with streak calculation, filtering, and pagination.

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Local Installation](#local-installation)
  - [Docker](#docker)
- [API Documentation](#api-documentation)
- [Authentication](#authentication)
- [API Endpoints](#api-endpoints)
  - [Auth](#auth-endpoints)
  - [Tasks](#task-endpoints)
  - [Habits](#habit-endpoints)
- [Request & Response Examples](#request--response-examples)
- [Running Tests](#running-tests)
- [Environment Variables](#environment-variables)

---

## Features

- **User Management** - Registration, login, and JWT-based authentication
- **Task CRUD** - Create, read, update, and delete one-time tasks
- **Habit CRUD** - Create, read, update, and delete recurring habits
- **Task Completion** - Mark tasks as done with automatic timestamp
- **Habit Tracking** - Log daily habit completions with streak calculation
- **Filtering** - Filter by status, priority, category, date, and search text
- **Pagination** - Paginated list endpoints with configurable page size
- **Data Isolation** - Users can only access their own data
- **Interactive Docs** - Swagger UI at `/docs` and ReDoc at `/redoc`
- **Automated Tests** - 60 tests covering auth, tasks, habits, and edge cases

## Tech Stack

| Component        | Technology                |
|------------------|---------------------------|
| Language         | Python 3.12               |
| Web Framework    | FastAPI 0.115             |
| Database         | SQLite (via SQLAlchemy)   |
| ORM              | SQLAlchemy 2.0            |
| Authentication   | JWT (python-jose)         |
| Password Hashing | bcrypt                    |
| Validation       | Pydantic v2               |
| Testing          | pytest + httpx            |
| Server           | Uvicorn                   |
| Containerization | Docker                    |

## Project Structure

```
.
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py             # Settings and environment variables
│   ├── database.py           # SQLAlchemy engine and session
│   ├── auth/
│   │   ├── __init__.py
│   │   └── dependencies.py   # Password hashing, JWT, auth dependency
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py           # User model
│   │   ├── task.py           # Task model with status/priority enums
│   │   └── habit.py          # Habit and HabitLog models
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── user.py           # User request/response schemas
│   │   ├── task.py           # Task request/response schemas
│   │   └── habit.py          # Habit request/response schemas
│   └── routes/
│       ├── __init__.py
│       ├── auth.py           # Registration, login, profile endpoints
│       ├── tasks.py          # Task CRUD endpoints
│       └── habits.py         # Habit CRUD + logging endpoints
├── tests/
│   ├── __init__.py
│   ├── conftest.py           # Test fixtures and database setup
│   ├── test_auth.py          # Authentication tests
│   ├── test_tasks.py         # Task endpoint tests
│   └── test_habits.py        # Habit endpoint tests
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10 or higher
- pip

### Local Installation

1. **Clone the repository:**

```bash
git clone https://github.com/nizarchemaou00/API-REST-de-gestion-de-t-ches-et-d-habitudes.git
cd API-REST-de-gestion-de-t-ches-et-d-habitudes
```

2. **Create a virtual environment (recommended):**

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**

```bash
pip install -r requirements.txt
```

4. **Configure environment variables:**

```bash
cp .env.example .env
# Edit .env and set a strong SECRET_KEY
```

5. **Start the server:**

```bash
uvicorn app.main:app --reload
```

The API is now running at `http://localhost:8000`.

- Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

### Docker

```bash
docker compose up --build
```

The API will be available at `http://localhost:8000`.

## API Documentation

FastAPI automatically generates interactive API documentation:

- **Swagger UI** - `http://localhost:8000/docs` - Interactive interface to test all endpoints
- **ReDoc** - `http://localhost:8000/redoc` - Alternative documentation format

## Authentication

The API uses **OAuth2 with JWT Bearer tokens**. All endpoints except registration, login, and the root endpoint require authentication.

1. Register a new account via `POST /auth/register`
2. Login via `POST /auth/login` to receive a JWT token
3. Include the token in the `Authorization` header: `Bearer <token>`

Passwords are securely hashed with **bcrypt** before storage.

## API Endpoints

### Auth Endpoints

| Method | Endpoint         | Description                     | Auth Required |
|--------|------------------|---------------------------------|---------------|
| POST   | `/auth/register` | Register a new user             | No            |
| POST   | `/auth/login`    | Login and get JWT token         | No            |
| GET    | `/auth/me`       | Get current user profile        | Yes           |

### Task Endpoints

| Method | Endpoint                  | Description                          | Auth Required |
|--------|---------------------------|--------------------------------------|---------------|
| POST   | `/tasks/`                 | Create a new task                    | Yes           |
| GET    | `/tasks/`                 | List tasks (with filters/pagination) | Yes           |
| GET    | `/tasks/{task_id}`        | Get a specific task                  | Yes           |
| PUT    | `/tasks/{task_id}`        | Update a task                        | Yes           |
| PATCH  | `/tasks/{task_id}/complete` | Mark a task as completed           | Yes           |
| DELETE | `/tasks/{task_id}`        | Delete a task                        | Yes           |

**Query Parameters for `GET /tasks/`:**

| Parameter   | Type   | Description                     |
|-------------|--------|---------------------------------|
| `status`    | string | Filter: `todo`, `in_progress`, `done` |
| `priority`  | string | Filter: `low`, `medium`, `high` |
| `category`  | string | Filter by category              |
| `due_before`| date   | Tasks due before this date      |
| `due_after` | date   | Tasks due after this date       |
| `search`    | string | Search in title and description |
| `page`      | int    | Page number (default: 1)        |
| `per_page`  | int    | Items per page (default: 20, max: 100) |

### Habit Endpoints

| Method | Endpoint                    | Description                            | Auth Required |
|--------|-----------------------------|----------------------------------------|---------------|
| POST   | `/habits/`                  | Create a new habit                     | Yes           |
| GET    | `/habits/`                  | List habits (with filters/pagination)  | Yes           |
| GET    | `/habits/{habit_id}`        | Get a specific habit (with streak)     | Yes           |
| PUT    | `/habits/{habit_id}`        | Update a habit                         | Yes           |
| DELETE | `/habits/{habit_id}`        | Delete a habit                         | Yes           |
| POST   | `/habits/{habit_id}/log`    | Log a habit completion for a day       | Yes           |
| GET    | `/habits/{habit_id}/logs`   | Get completion logs (date filterable)  | Yes           |

**Query Parameters for `GET /habits/`:**

| Parameter   | Type   | Description                            |
|-------------|--------|----------------------------------------|
| `frequency` | string | Filter: `daily`, `weekly`, `monthly`  |
| `category`  | string | Filter by category                     |
| `is_active` | bool   | Filter by active status                |
| `search`    | string | Search in name and description         |
| `page`      | int    | Page number (default: 1)               |
| `per_page`  | int    | Items per page (default: 20, max: 100) |

## Request & Response Examples

### Register a New User

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "email": "alice@example.com", "password": "mypassword123"}'
```

**Response (201):**

```json
{
  "id": 1,
  "username": "alice",
  "email": "alice@example.com",
  "is_active": true,
  "created_at": "2026-02-28T12:00:00"
}
```

### Login

```bash
curl -X POST http://localhost:8000/auth/login \
  -d "username=alice&password=mypassword123"
```

**Response (200):**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Create a Task

```bash
curl -X POST http://localhost:8000/tasks/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Buy groceries",
    "description": "Milk, eggs, bread",
    "priority": "high",
    "category": "personal",
    "due_date": "2026-03-05"
  }'
```

**Response (201):**

```json
{
  "id": 1,
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "status": "todo",
  "priority": "high",
  "category": "personal",
  "due_date": "2026-03-05",
  "completed_at": null,
  "created_at": "2026-02-28T12:01:00",
  "updated_at": "2026-02-28T12:01:00",
  "owner_id": 1
}
```

### List Tasks with Filters

```bash
curl "http://localhost:8000/tasks/?status=todo&priority=high&page=1&per_page=10" \
  -H "Authorization: Bearer <token>"
```

**Response (200):**

```json
{
  "tasks": [
    {
      "id": 1,
      "title": "Buy groceries",
      "status": "todo",
      "priority": "high",
      "category": "personal",
      "due_date": "2026-03-05",
      "completed_at": null,
      "created_at": "2026-02-28T12:01:00",
      "updated_at": "2026-02-28T12:01:00",
      "owner_id": 1
    }
  ],
  "total": 1,
  "page": 1,
  "per_page": 10,
  "pages": 1
}
```

### Mark a Task as Completed

```bash
curl -X PATCH http://localhost:8000/tasks/1/complete \
  -H "Authorization: Bearer <token>"
```

### Create a Habit

```bash
curl -X POST http://localhost:8000/habits/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Morning Exercise",
    "description": "30 minutes of stretching and cardio",
    "frequency": "daily",
    "category": "health",
    "target_count": 1
  }'
```

**Response (201):**

```json
{
  "id": 1,
  "name": "Morning Exercise",
  "description": "30 minutes of stretching and cardio",
  "frequency": "daily",
  "category": "health",
  "target_count": 1,
  "is_active": true,
  "created_at": "2026-02-28T12:02:00",
  "updated_at": "2026-02-28T12:02:00",
  "owner_id": 1,
  "current_streak": 0,
  "logs": []
}
```

### Log a Habit Completion

```bash
curl -X POST http://localhost:8000/habits/1/log \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"completed_date": "2026-02-28", "note": "Felt great today!"}'
```

**Response (201):**

```json
{
  "id": 1,
  "completed_date": "2026-02-28",
  "count": 1,
  "note": "Felt great today!",
  "created_at": "2026-02-28T12:03:00",
  "habit_id": 1
}
```

### Get a Habit (with Streak)

```bash
curl http://localhost:8000/habits/1 \
  -H "Authorization: Bearer <token>"
```

**Response (200):**

```json
{
  "id": 1,
  "name": "Morning Exercise",
  "description": "30 minutes of stretching and cardio",
  "frequency": "daily",
  "category": "health",
  "target_count": 1,
  "is_active": true,
  "created_at": "2026-02-28T12:02:00",
  "updated_at": "2026-02-28T12:02:00",
  "owner_id": 1,
  "current_streak": 1,
  "logs": [
    {
      "id": 1,
      "completed_date": "2026-02-28",
      "count": 1,
      "note": "Felt great today!",
      "created_at": "2026-02-28T12:03:00",
      "habit_id": 1
    }
  ]
}
```

## Running Tests

The project includes 60 automated tests covering authentication, tasks, habits, and edge cases.

```bash
python3 -m pytest tests/ -v
```

**Test coverage includes:**

- User registration and login (valid/invalid inputs)
- JWT token verification (valid, missing, invalid tokens)
- Task CRUD operations
- Task completion and reopening
- Task filtering by status, priority, category, date, and text search
- Task pagination
- Habit CRUD operations
- Habit completion logging (including same-day accumulation)
- Habit streak calculation (consecutive days and broken streaks)
- Habit filtering and pagination
- Data isolation between users (users cannot access each other's data)
- Proper HTTP status codes for all error cases (401, 404, 422)

## Environment Variables

| Variable                     | Default                           | Description             |
|------------------------------|-----------------------------------|-------------------------|
| `SECRET_KEY`                 | `dev-secret-key-change-in-production` | JWT signing key     |
| `ALGORITHM`                  | `HS256`                           | JWT algorithm           |
| `ACCESS_TOKEN_EXPIRE_MINUTES`| `30`                              | Token expiration time   |
| `DATABASE_URL`               | `sqlite:///./taskhabits.db`       | Database connection URL |

---

Built with FastAPI, SQLAlchemy, and JWT authentication.
