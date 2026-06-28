# 📋 Task Tracker API

> A production-quality, full-stack **Task Tracker** built with **FastAPI**, **SQLite**, and a **Streamlit** frontend — containerized with a multi-stage Docker setup and powered by strict **Pydantic v2** data validation.

---

## 🗂️ Table of Contents

1. [Project Overview](#-project-overview)
2. [Architecture](#-architecture)
3. [Tech Stack](#-tech-stack)
4. [Project Structure](#-project-structure)
5. [Feature 1 — CRUD API Running on Uvicorn](#-feature-1--crud-api-running-on-uvicorn)
6. [Feature 2 — Pydantic Field Validators for Strict Business Logic](#-feature-2--pydantic-field-validators-for-strict-business-logic)
7. [Feature 3 — Multi-Stage Dockerfile](#-feature-3--multi-stage-dockerfile)
8. [API Endpoints Reference](#-api-endpoints-reference)
9. [Environment Variables](#-environment-variables)
10. [Running Locally (without Docker)](#-running-locally-without-docker)
11. [Running with Docker](#-running-with-docker)
12. [Streamlit Frontend](#-streamlit-frontend)
13. [Error Handling](#-error-handling)

---

## 🌟 Project Overview

Task Tracker is a full-stack application that allows users to:

- ✅ **Create** tasks with title, description, priority, status, and due date
- 📋 **List** all tasks with filtering by status, priority, and keyword search
- ✏️ **Update** any task field with partial-update support
- 🗑️ **Delete** tasks
- 📊 **View** a statistics dashboard — total, completed, pending, overdue tasks
- 🔍 **Search** across task title and description with case-insensitive matching
- 📄 **Browse** fully interactive auto-generated API documentation (Swagger UI + ReDoc)

---

## 🏗️ Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                         User's Browser                           │
│                                                                  │
│   ┌──────────────────────────────────────────────────────────┐   │
│   │            Streamlit Frontend  (port 8501)               │   │
│   │     Dashboard · Task List · Create Form · API Docs       │   │
│   └─────────────────────┬────────────────────────────────────┘   │
│                         │  HTTP (httpx async calls)              │
│   ┌─────────────────────▼────────────────────────────────────┐   │
│   │             FastAPI Backend  (port 8000)                  │   │
│   │   Routing · Pydantic Validation · Business Logic · CORS  │   │
│   └─────────────────────┬────────────────────────────────────┘   │
│                         │  SQLAlchemy Async ORM                  │
│   ┌─────────────────────▼────────────────────────────────────┐   │
│   │          SQLite Database  (tasks.db)                      │   │
│   │          Persistent local file-based storage             │   │
│   └──────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────┘
```

Each layer has a **single, strict responsibility**:

| Layer | Files | Responsibility |
|---|---|---|
| **Routes** | `backend/routers/tasks.py` | HTTP routing only — no SQL |
| **Business Logic / Validation** | `backend/schemas.py` | Pydantic validation, enums, field constraints |
| **CRUD** | `backend/crud.py` | All database queries — no HTTP logic |
| **ORM Model** | `backend/models.py` | SQLAlchemy table definition |
| **DB Setup** | `backend/database.py` | Async engine, session factory |
| **App Entry** | `backend/main.py` | FastAPI app, middleware, exception handlers |
| **Frontend** | `frontend/app.py` | Streamlit UI — all pages, forms, charts |

---

## 🛠️ Tech Stack

| Technology | Version | Purpose |
|---|---|---|
| **Python** | 3.11+ | Primary language |
| **FastAPI** | 0.111.0 | Backend REST API framework |
| **Uvicorn** | 0.29.0 | ASGI server (runs FastAPI) |
| **SQLite** | Built-in | File-based SQL database |
| **SQLAlchemy** | 2.0.30 | Async ORM |
| **aiosqlite** | 0.20.0 | Async SQLite driver |
| **Pydantic** | 2.7.1 | Request/response validation with field validators |
| **pydantic-settings** | 2.2.1 | Settings management |
| **Streamlit** | 1.35.0 | Python-first frontend UI |
| **httpx** | 0.27.0 | Async HTTP client (Streamlit → FastAPI) |
| **python-dotenv** | 1.0.1 | Load `.env` config |

---

## 📁 Project Structure

```
task-tracker/
│
├── backend/                        # All FastAPI backend code
│   ├── main.py                     # App entry point — CORS, lifespan, exception handlers
│   ├── database.py                 # Async engine, session factory, Base declaration
│   ├── models.py                   # SQLAlchemy ORM model (Task table)
│   ├── schemas.py                  # Pydantic schemas + field validators
│   ├── crud.py                     # All DB operations (create, read, update, delete)
│   └── routers/
│       └── tasks.py                # All /tasks routes (GET, POST, PUT, DELETE)
│
├── frontend/
│   └── app.py                      # Streamlit UI — all pages and components
│
├── Dockerfile                      # Multi-stage Dockerfile (builder / backend / frontend)
├── docker-compose.yml              # Orchestrates backend + frontend services
├── .env                            # Local environment variables (not committed)
├── .env.example                    # Safe template for .env
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ✅ Feature 1 — CRUD API Running on Uvicorn

The backend is a fully async **FastAPI** application served by **Uvicorn** (ASGI). It exposes a complete set of RESTful CRUD endpoints for managing tasks.

### How it's structured

The codebase follows a clean **separation-of-concerns** pattern:

```
HTTP Request → routers/tasks.py → crud.py → models.py → database.py (SQLite)
```

**`backend/routers/tasks.py`** — Route definitions only:

```python
router = APIRouter(prefix="/tasks", tags=["Tasks"])

# Stats is registered FIRST to prevent FastAPI matching "stats" as a task_id
@router.get("/stats", response_model=TaskStats)
async def get_stats(db: AsyncSession = Depends(get_db)):
    return await crud.get_task_stats(db)

@router.get("", response_model=List[TaskOut])
async def list_tasks(
    status: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    skip: int = Query(0),
    limit: int = Query(100),
    db: AsyncSession = Depends(get_db)
):
    return await crud.get_all_tasks(db, status=status, priority=priority, search=search, skip=skip, limit=limit)

@router.post("", response_model=TaskOut, status_code=201)
async def create_task(task: TaskCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_task(db, task)

@router.get("/{task_id}", response_model=TaskOut)
async def get_task(task_id: int, db: AsyncSession = Depends(get_db)):
    return await crud.get_task(db, task_id)

@router.put("/{task_id}", response_model=TaskOut)
async def update_task(task_id: int, task: TaskUpdate, db: AsyncSession = Depends(get_db)):
    return await crud.update_task(db, task_id, task)

@router.delete("/{task_id}")
async def delete_task(task_id: int, db: AsyncSession = Depends(get_db)):
    return await crud.delete_task(db, task_id)
```

**`backend/crud.py`** — All SQL logic lives here, nowhere else:

```python
async def get_all_tasks(db, status=None, priority=None, search=None, skip=0, limit=100):
    query = select(Task)
    if status and status.lower() != "all":
        query = query.where(Task.status == status)
    if priority and priority.lower() != "all":
        query = query.where(Task.priority == priority)
    if search:
        search_term = f"%{search}%"
        query = query.where(
            or_(Task.title.ilike(search_term), Task.description.ilike(search_term))
        )
    query = query.order_by(Task.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return list(result.scalars().all())
```

**`backend/main.py`** — Application bootstrap:

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Automatically creates the tasks table on startup if it doesn't exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(title=APP_TITLE, version=APP_VERSION, lifespan=lifespan)
```

**Run locally with Uvicorn:**

```bash
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

The `--reload` flag enables hot-reloading during development. For production, remove it and set `workers` as needed.

---

## 🔒 Feature 2 — Pydantic Field Validators for Strict Business Logic

All request and response schemas live in **`backend/schemas.py`** and use **Pydantic v2** for validation. Fields carry explicit constraints, and custom `@field_validator` methods enforce business rules that go beyond simple type checking.

### Enum-based status and priority enforcement

Instead of accepting any arbitrary string for `status` or `priority`, the API uses Python `Enum` types that Pydantic enforces automatically:

```python
class TaskStatus(str, Enum):
    todo        = "todo"
    in_progress = "in_progress"
    done        = "done"

class TaskPriority(str, Enum):
    low    = "low"
    medium = "medium"
    high   = "high"
```

Sending `"status": "completed"` or `"priority": "urgent"` returns an automatic `422 Unprocessable Entity`.

### Field-level constraints on `TaskCreate`

```python
class TaskCreate(BaseModel):
    title:       str           = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None)
    status:      TaskStatus    = Field(TaskStatus.todo)
    priority:    TaskPriority  = Field(TaskPriority.medium)
    due_date:    Optional[date] = Field(None)
```

| Field | Constraint | What it enforces |
|---|---|---|
| `title` | `min_length=1, max_length=200` | Cannot be empty; cannot exceed 200 characters |
| `status` | `TaskStatus` enum | Only `"todo"`, `"in_progress"`, `"done"` are valid |
| `priority` | `TaskPriority` enum | Only `"low"`, `"medium"`, `"high"` are valid |
| `due_date` | `Optional[date]` | Must be a valid ISO date (`YYYY-MM-DD`) if provided |

### Custom `@field_validator` — Blank title prevention

```python
@field_validator("title")
@classmethod
def title_must_not_be_blank(cls, v: str) -> str:
    if not v.strip():
        raise ValueError("Title cannot be blank or whitespace only.")
    return v.strip()
```

This validator:
- Rejects titles that are **only whitespace** (e.g., `"   "`) — even though `min_length=1` passes for whitespace strings
- **Strips** surrounding whitespace from valid titles before they are saved to the database

### Partial update with `TaskUpdate`

```python
class TaskUpdate(BaseModel):
    title:       Optional[str]          = Field(None, min_length=1, max_length=200)
    description: Optional[str]          = Field(None)
    status:      Optional[TaskStatus]   = Field(None)
    priority:    Optional[TaskPriority] = Field(None)
    due_date:    Optional[date]         = Field(None)
```

`model_dump(exclude_unset=True)` in the CRUD layer means **only sent fields are updated** — no accidental overwrites.

### ORM-mode response schema

```python
class TaskOut(BaseModel):
    id:          int
    title:       str
    description: Optional[str]
    status:      TaskStatus
    priority:    TaskPriority
    due_date:    Optional[date]
    created_at:  datetime
    updated_at:  datetime

    model_config = {"from_attributes": True}  # Pydantic v2 ORM mode
```

`from_attributes=True` allows Pydantic to directly read values from the SQLAlchemy ORM object, without manual serialization.

---

## 🐳 Feature 3 — Multi-Stage Dockerfile

The `Dockerfile` is structured in **three independent stages** to produce minimal, secure production images with no compiler tools, no pip cache, and no build artifacts in the final images.

```
┌──────────────────────┐
│  Stage 1 — builder   │  ← Installs all deps into /opt/venv
│  python:3.11-slim    │    gcc, pip, build-essential (NOT in final image)
└──────────┬───────────┘
           │  COPY --from=builder /opt/venv
     ┌─────┴──────────────┐     ┌─────────────────────┐
     │  Stage 2 — backend │     │  Stage 3 — frontend │
     │  python:3.11-slim  │     │  python:3.11-slim   │
     │  FastAPI + Uvicorn │     │  Streamlit app      │
     │  Port 8000         │     │  Port 8501          │
     └────────────────────┘     └─────────────────────┘
```

### Stage 1 — Builder

```dockerfile
FROM python:3.11-slim AS builder

WORKDIR /app

# Build tools (gcc etc.) — used only here, never in the final image
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Isolated venv so we can COPY just this one directory to the final stage
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Cache this layer — only re-runs when requirements.txt changes
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt
```

**Why a virtual environment?** — It allows copying a single self-contained `/opt/venv` directory to the next stage using `COPY --from=builder`, leaving all compilers and pip infrastructure behind.

### Stage 2 — Backend (FastAPI + Uvicorn)

```dockerfile
FROM python:3.11-slim AS backend

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY backend/   ./backend/
COPY .env.example .env

# Named volume mount point for SQLite persistence
RUN mkdir -p /app/data
ENV DATABASE_URL="sqlite+aiosqlite:///./data/tasks.db"

# Non-root user for container security
RUN useradd --no-create-home --shell /bin/false appuser && \
    chown -R appuser:appuser /app
USER appuser

EXPOSE 8000
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Security highlights:**
- Runs as non-root `appuser`
- No pip, no compiler in this image
- `--host 0.0.0.0` is required so Uvicorn accepts connections from outside the container

### Stage 3 — Frontend (Streamlit)

```dockerfile
FROM python:3.11-slim AS frontend

WORKDIR /app

COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY frontend/  ./frontend/
COPY .env.example .env

ENV API_BASE_URL="http://backend:8000"

RUN useradd --no-create-home --shell /bin/false appuser && \
    chown -R appuser:appuser /app
USER appuser

EXPOSE 8501
CMD ["streamlit", "run", "frontend/app.py", \
     "--server.port=8501", \
     "--server.address=0.0.0.0", \
     "--server.headless=true"]
```

**Note:** `API_BASE_URL=http://backend:8000` uses Docker's internal DNS — `backend` resolves to the FastAPI service name defined in `docker-compose.yml`.

### Docker Compose

The `docker-compose.yml` orchestrates both services, wires networking, and adds health checking:

```yaml
services:
  backend:
    build:
      context: .
      target: backend          # targets Stage 2 from the Dockerfile
    ports:
      - "8000:8000"
    volumes:
      - task_data:/app/data    # SQLite persists across restarts
    healthcheck:
      test: ["CMD", "python", "-c",
             "import urllib.request; urllib.request.urlopen('http://localhost:8000/')"]
      interval: 15s
      timeout: 5s
      retries: 3

  frontend:
    build:
      context: .
      target: frontend         # targets Stage 3 from the Dockerfile
    ports:
      - "8501:8501"
    environment:
      API_BASE_URL: "http://backend:8000"
    depends_on:
      backend:
        condition: service_healthy   # waits for backend health check to pass

volumes:
  task_data:   # named volume — survives docker compose down
```

---

## 📡 API Endpoints Reference

Base URL: `http://127.0.0.1:8000`  
Swagger UI: `http://127.0.0.1:8000/docs`  
ReDoc: `http://127.0.0.1:8000/redoc`

| Method | Endpoint | Description | Response |
|---|---|---|---|
| `GET` | `/` | Health check | `200` |
| `GET` | `/tasks` | List all tasks (filterable) | `200 List[TaskOut]` |
| `POST` | `/tasks` | Create a new task | `201 TaskOut` |
| `GET` | `/tasks/stats` | Task statistics | `200 TaskStats` |
| `GET` | `/tasks/{id}` | Get single task | `200 TaskOut` |
| `PUT` | `/tasks/{id}` | Partial update | `200 TaskOut` |
| `DELETE` | `/tasks/{id}` | Delete task | `200 message` |

### Query parameters for `GET /tasks`

| Param | Type | Example |
|---|---|---|
| `status` | string | `?status=todo` |
| `priority` | string | `?priority=high` |
| `search` | string | `?search=meeting` |
| `skip` | int | `?skip=0` |
| `limit` | int | `?limit=20` |

### Example: Create a Task

```bash
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Write unit tests",
    "description": "Cover all CRUD endpoints",
    "status": "todo",
    "priority": "high",
    "due_date": "2024-07-15"
  }'
```

```json
{
  "id": 1,
  "title": "Write unit tests",
  "description": "Cover all CRUD endpoints",
  "status": "todo",
  "priority": "high",
  "due_date": "2024-07-15",
  "created_at": "2024-06-10T09:00:00",
  "updated_at": "2024-06-10T09:00:00"
}
```

### Example: Get Statistics

```bash
curl http://127.0.0.1:8000/tasks/stats
```

```json
{
  "total": 12,
  "todo": 5,
  "in_progress": 3,
  "done": 4,
  "overdue": 2,
  "high_priority": 4
}
```

---

## ⚙️ Environment Variables

Copy `.env.example` to `.env` and update as needed:

```env
APP_TITLE=Task Tracker API
APP_VERSION=1.0.0
DEBUG=True
DATABASE_URL=sqlite+aiosqlite:///./tasks.db
HOST=127.0.0.1
BACKEND_PORT=8000
FRONTEND_PORT=8501
API_BASE_URL=http://127.0.0.1:8000
```

> **Never commit `.env`** — it is excluded in `.gitignore`. Commit only `.env.example`.

---

## 🚀 Running Locally (without Docker)

### Prerequisites

- Python 3.11+

### 1. Clone and create a virtual environment

```bash
git clone <repo-url>
cd task-tracker

python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up environment variables

```bash
cp .env.example .env
```

### 4. Start the FastAPI backend

```bash
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```

The API is now available at:
- API: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

### 5. Start the Streamlit frontend (separate terminal)

```bash
streamlit run frontend/app.py
```

The Streamlit UI is available at: `http://127.0.0.1:8501`

---

## 🐳 Running with Docker

### Build and start all services

```bash
docker compose up --build
```

### Access the services

| Service | URL |
|---|---|
| FastAPI Backend | `http://localhost:8000` |
| Swagger UI | `http://localhost:8000/docs` |
| Streamlit Frontend | `http://localhost:8501` |

### Stop services

```bash
docker compose down
```

> The SQLite database is stored in a **named Docker volume** (`task_data`) and persists across `docker compose down` / `docker compose up` cycles. To fully reset the database, run `docker compose down -v`.

### Build individual stages

```bash
# Backend only
docker build --target backend -t task-tracker-backend .

# Frontend only
docker build --target frontend -t task-tracker-frontend .
```

---

## 🖥️ Streamlit Frontend

The Streamlit frontend (`frontend/app.py`) connects to the FastAPI backend via `httpx` and provides four pages:

| Page | Description |
|---|---|
| 📊 **Dashboard** | Metrics (total, todo, in-progress, done, overdue), progress charts, overdue task table, upcoming due dates |
| 📋 **All Tasks** | Filterable/searchable task list with inline edit and delete with confirmation |
| ➕ **New Task** | Create form with client-side validation, character counter, date picker |
| 📖 **API Docs** | Links to Swagger UI and ReDoc with a quick endpoint reference |

---

## 🛡️ Error Handling

| Scenario | HTTP Status | Response |
|---|---|---|
| Task not found | `404 Not Found` | `{"detail": "Task with ID {id} not found."}` |
| Invalid field value | `422 Unprocessable Entity` | Auto-generated by FastAPI/Pydantic |
| Blank title submitted | `422 Unprocessable Entity` | `{"detail": "Title cannot be blank or whitespace only."}` |
| Invalid status/priority | `422 Unprocessable Entity` | Auto-generated enum validation error |
| Unexpected server error | `500 Internal Server Error` | `{"detail": "Internal server error. Please try again."}` |

The global exception handler in `main.py` catches all unhandled exceptions and returns a clean `500` response — stack traces are **never** exposed in production responses.

---

## 📜 License

This project is for educational and portfolio purposes.
