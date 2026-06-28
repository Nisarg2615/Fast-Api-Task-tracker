# 📋 Task Tracker — Full Project Specification

> **Project Type:** End-to-End Web Application  
> **Assigned To:** Antigravity (Developer)  
> **Prepared By:** Nisarg Parmar (Mike)  
> **Stack:** FastAPI · SQLite (SQLAlchemy) · Streamlit  
> **Goal:** Build a clean, production-quality Task Tracker with a beautiful Streamlit UI and a fully documented REST API.

---

## 📌 Table of Contents

1. [Project Overview](#1-project-overview)
2. [Tech Stack & Versions](#2-tech-stack--versions)
3. [Project Folder Structure](#3-project-folder-structure)
4. [Environment Variables](#4-environment-variables)
5. [Database Schema (SQL)](#5-database-schema-sql)
6. [Pydantic Schemas (Request/Response Models)](#6-pydantic-schemas-requestresponse-models)
7. [API Endpoints — Full Reference](#7-api-endpoints--full-reference)
8. [Error Handling Standard](#8-error-handling-standard)
9. [Streamlit UI — Design & UX Specification](#9-streamlit-ui--design--ux-specification)
10. [Code Quality Standards](#10-code-quality-standards)
11. [Setup & Run Instructions](#11-setup--run-instructions)
12. [Dependencies (requirements.txt)](#12-dependencies-requirementstxt)

---

## 1. Project Overview

### What are we building?

A **Task Tracker** — a full-stack mini-application that allows users to:

- ✅ Create tasks with title, description, priority, status, and due date
- 📋 View all tasks in a filterable, sortable list
- ✏️ Update any task field (edit title, change status, reassign priority)
- 🗑️ Delete tasks (with confirmation)
- 📊 View a dashboard with task statistics (total, completed, pending, overdue)
- 🔍 Filter tasks by status, priority, or keyword search

### Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        User's Browser                           │
│                                                                 │
│   ┌──────────────────────────────────────────────────────────┐  │
│   │              Streamlit Frontend  (port 8501)             │  │
│   │      Beautiful UI — Forms, Tables, Metrics, Filters      │  │
│   └────────────────────────┬─────────────────────────────────┘  │
│                            │  HTTP Requests                      │
│   ┌────────────────────────▼─────────────────────────────────┐  │
│   │               FastAPI Backend  (port 8000)               │  │
│   │     REST API — Validation, Business Logic, Routing       │  │
│   └────────────────────────┬─────────────────────────────────┘  │
│                            │  SQLAlchemy ORM                     │
│   ┌────────────────────────▼─────────────────────────────────┐  │
│   │             SQLite Database  (tasks.db)                  │  │
│   │           Persistent local file-based storage            │  │
│   └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Tech Stack & Versions

| Technology | Version | Purpose |
|---|---|---|
| **Python** | 3.11+ | Primary language |
| **FastAPI** | 0.111+ | Backend REST API framework |
| **Uvicorn** | 0.29+ | ASGI server to run FastAPI |
| **SQLite** | Built-in | File-based SQL database (zero setup) |
| **SQLAlchemy** | 2.0+ | Async ORM for database operations |
| **Pydantic** | v2 | Request/response data validation |
| **Streamlit** | 1.35+ | Frontend UI framework (Python-only) |
| **python-dotenv** | 1.0+ | Load `.env` config into the app |
| **httpx** | 0.27+ | Async HTTP client (Streamlit → FastAPI calls) |
| **aiosqlite** | 0.20+ | Async driver for SQLite |

---

## 3. Project Folder Structure

```
task-tracker/
│
├── backend/                        # All FastAPI backend code
│   ├── main.py                     # FastAPI app entry point, CORS, router registration
│   ├── database.py                 # DB engine, session factory, Base declaration
│   ├── models.py                   # SQLAlchemy ORM model (Task table)
│   ├── schemas.py                  # Pydantic schemas: TaskCreate, TaskUpdate, TaskOut
│   ├── crud.py                     # All DB operations: create, read, update, delete
│   └── routers/
│       └── tasks.py                # All /tasks routes (GET, POST, PUT, DELETE)
│
├── frontend/
│   └── app.py                      # Streamlit UI — all pages and components
│
├── .env                            # Environment variables (never commit to Git)
├── .env.example                    # Template for .env (safe to commit)
├── .gitignore                      # Ignore .env, __pycache__, *.db, .venv
├── requirements.txt                # All Python dependencies
└── README.md                       # Setup and run instructions
```

### File Responsibilities — Quick Reference

| File | Responsibility |
|---|---|
| `main.py` | Create FastAPI app, register routers, configure CORS |
| `database.py` | Setup async SQLAlchemy engine + session + Base |
| `models.py` | Define the `Task` SQL table as a Python class |
| `schemas.py` | Define what data comes in and goes out of API |
| `crud.py` | All SQL queries — no route logic here |
| `routers/tasks.py` | HTTP route definitions — no SQL logic here |
| `frontend/app.py` | All Streamlit pages, forms, tables, charts |

> **Rule:** Each file must do ONE thing. Never put SQL in routes. Never put HTTP logic in CRUD.

---

## 4. Environment Variables

### `.env` file (local only, never commit)

```env
# Application
APP_TITLE=Task Tracker API
APP_VERSION=1.0.0
DEBUG=True

# Database
DATABASE_URL=sqlite+aiosqlite:///./tasks.db

# Server
HOST=127.0.0.1
BACKEND_PORT=8000

# Frontend
FRONTEND_PORT=8501
API_BASE_URL=http://127.0.0.1:8000
```

### `.env.example` file (commit this — it's safe)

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

### Loading env vars in code

```python
# backend/config.py (optional — recommended for clean access)
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_TITLE: str
    APP_VERSION: str
    DATABASE_URL: str
    API_BASE_URL: str
    DEBUG: bool = False

    class Config:
        env_file = ".env"

settings = Settings()
```

---

## 5. Database Schema (SQL)

### Table: `tasks`

```sql
CREATE TABLE tasks (
    id          INTEGER     PRIMARY KEY AUTOINCREMENT,
    title       VARCHAR(200) NOT NULL,
    description TEXT,
    status      VARCHAR(20)  NOT NULL DEFAULT 'todo',
    priority    VARCHAR(10)  NOT NULL DEFAULT 'medium',
    due_date    DATE,
    created_at  DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

### Column Definitions

| Column | Type | Required | Default | Notes |
|---|---|---|---|---|
| `id` | INTEGER | Auto | Auto | Primary Key, auto-incremented |
| `title` | VARCHAR(200) | ✅ Yes | — | Short task name |
| `description` | TEXT | ❌ No | `null` | Optional details |
| `status` | VARCHAR(20) | ✅ Yes | `todo` | Enum: `todo`, `in_progress`, `done` |
| `priority` | VARCHAR(10) | ✅ Yes | `medium` | Enum: `low`, `medium`, `high` |
| `due_date` | DATE | ❌ No | `null` | Optional target completion date |
| `created_at` | DATETIME | Auto | Now | Auto-set on creation |
| `updated_at` | DATETIME | Auto | Now | Auto-updated on every change |

### SQLAlchemy ORM Model (`models.py`)

```python
from sqlalchemy import Column, Integer, String, Text, Date, DateTime, func
from backend.database import Base

class Task(Base):
    __tablename__ = "tasks"

    id          = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title       = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    status      = Column(String(20), nullable=False, default="todo")
    priority    = Column(String(10), nullable=False, default="medium")
    due_date    = Column(Date, nullable=True)
    created_at  = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at  = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
```

### Valid Enum Values

```python
# Use Python Enum classes for status and priority
from enum import Enum

class TaskStatus(str, Enum):
    todo        = "todo"
    in_progress = "in_progress"
    done        = "done"

class TaskPriority(str, Enum):
    low    = "low"
    medium = "medium"
    high   = "high"
```

---

## 6. Pydantic Schemas (Request/Response Models)

All schemas live in `backend/schemas.py`.

```python
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import date, datetime
from enum import Enum

# ─── Enums ────────────────────────────────────────────────────────────────────

class TaskStatus(str, Enum):
    todo        = "todo"
    in_progress = "in_progress"
    done        = "done"

class TaskPriority(str, Enum):
    low    = "low"
    medium = "medium"
    high   = "high"

# ─── Request Schemas ──────────────────────────────────────────────────────────

class TaskCreate(BaseModel):
    """Schema for creating a new task. All required fields must be present."""
    title:       str          = Field(..., min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, description="Optional task details")
    status:      TaskStatus   = Field(TaskStatus.todo, description="Current task status")
    priority:    TaskPriority = Field(TaskPriority.medium, description="Task priority level")
    due_date:    Optional[date] = Field(None, description="Optional deadline (YYYY-MM-DD)")

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Title cannot be blank or whitespace only.")
        return v.strip()


class TaskUpdate(BaseModel):
    """Schema for updating a task. All fields are optional — send only what changes."""
    title:       Optional[str]          = Field(None, min_length=1, max_length=200)
    description: Optional[str]          = Field(None)
    status:      Optional[TaskStatus]   = Field(None)
    priority:    Optional[TaskPriority] = Field(None)
    due_date:    Optional[date]         = Field(None)


# ─── Response Schema ──────────────────────────────────────────────────────────

class TaskOut(BaseModel):
    """Schema for task data returned by the API."""
    id:          int
    title:       str
    description: Optional[str]
    status:      TaskStatus
    priority:    TaskPriority
    due_date:    Optional[date]
    created_at:  datetime
    updated_at:  datetime

    model_config = {"from_attributes": True}  # Pydantic v2 ORM mode


# ─── Summary Schema ───────────────────────────────────────────────────────────

class TaskStats(BaseModel):
    """Summary statistics returned by the /tasks/stats endpoint."""
    total:       int
    todo:        int
    in_progress: int
    done:        int
    overdue:     int   # Tasks past due_date and not done
    high_priority: int
```

---

## 7. API Endpoints — Full Reference

Base URL: `http://127.0.0.1:8000`  
Interactive Docs: `http://127.0.0.1:8000/docs`

### Summary Table

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Health check |
| `GET` | `/tasks` | Get all tasks (with optional filters) |
| `POST` | `/tasks` | Create a new task |
| `GET` | `/tasks/stats` | Get task statistics |
| `GET` | `/tasks/{task_id}` | Get a single task by ID |
| `PUT` | `/tasks/{task_id}` | Update a task (partial update supported) |
| `DELETE` | `/tasks/{task_id}` | Delete a task |

---

### `GET /` — Health Check

**Response `200 OK`:**
```json
{
  "status": "ok",
  "message": "Task Tracker API is running",
  "version": "1.0.0"
}
```

---

### `GET /tasks` — List All Tasks

**Query Parameters (all optional):**

| Param | Type | Description | Example |
|---|---|---|---|
| `status` | string | Filter by status | `?status=todo` |
| `priority` | string | Filter by priority | `?priority=high` |
| `search` | string | Search in title/description | `?search=meeting` |
| `skip` | int | Pagination offset | `?skip=0` |
| `limit` | int | Max items to return (max 100) | `?limit=20` |

**Response `200 OK`:**
```json
[
  {
    "id": 1,
    "title": "Design database schema",
    "description": "Create the ERD and SQL migration files",
    "status": "done",
    "priority": "high",
    "due_date": "2024-06-30",
    "created_at": "2024-06-01T10:00:00",
    "updated_at": "2024-06-02T14:30:00"
  }
]
```

---

### `POST /tasks` — Create Task

**Request Body:**
```json
{
  "title": "Write unit tests",
  "description": "Cover all CRUD endpoints with pytest",
  "status": "todo",
  "priority": "high",
  "due_date": "2024-07-15"
}
```

**Response `201 Created`:**
```json
{
  "id": 5,
  "title": "Write unit tests",
  "description": "Cover all CRUD endpoints with pytest",
  "status": "todo",
  "priority": "high",
  "due_date": "2024-07-15",
  "created_at": "2024-06-10T09:00:00",
  "updated_at": "2024-06-10T09:00:00"
}
```

**Validation Errors `422 Unprocessable Entity`:**
```json
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "title"],
      "msg": "Field required"
    }
  ]
}
```

---

### `GET /tasks/stats` — Task Statistics

> ⚠️ **Important:** This route must be registered BEFORE `/tasks/{task_id}` in the router, otherwise FastAPI will try to match `stats` as a task ID.

**Response `200 OK`:**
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

### `GET /tasks/{task_id}` — Get Single Task

**Path Parameter:** `task_id` (integer)

**Response `200 OK`:** Single TaskOut object (same format as above)

**Response `404 Not Found`:**
```json
{
  "detail": "Task with ID 99 not found."
}
```

---

### `PUT /tasks/{task_id}` — Update Task

Send only the fields you want to change.

**Request Body (partial update):**
```json
{
  "status": "done"
}
```

**Response `200 OK`:** Updated TaskOut object

**Response `404 Not Found`:**
```json
{
  "detail": "Task with ID 99 not found."
}
```

---

### `DELETE /tasks/{task_id}` — Delete Task

**Response `200 OK`:**
```json
{
  "message": "Task with ID 5 has been deleted successfully."
}
```

**Response `404 Not Found`:**
```json
{
  "detail": "Task with ID 99 not found."
}
```

---

## 8. Error Handling Standard

### Rules

1. **All 404s** must return `{"detail": "Task with ID {id} not found."}`
2. **All 422s** are handled automatically by FastAPI/Pydantic — do not override
3. **All 500s** must be caught and return `{"detail": "Internal server error. Please try again."}` — never expose stack traces in production
4. **Never return plain strings as errors** — always use `HTTPException` or the standard JSON format

### Example Pattern in `crud.py`

```python
from fastapi import HTTPException

async def get_task(db: AsyncSession, task_id: int) -> Task:
    task = await db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task with ID {task_id} not found.")
    return task
```

### Global Exception Handler in `main.py`

```python
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Please try again."}
    )
```

---

## 9. Streamlit UI — Design & UX Specification

### 9.1 Design System

#### Color Palette

| Role | Hex | Usage |
|---|---|---|
| Primary Accent | `#4F46E5` | Buttons, links, active states |
| Primary Dark | `#3730A3` | Button hover |
| Success | `#10B981` | Done status, success messages |
| Warning | `#F59E0B` | In-progress status, medium priority |
| Danger | `#EF4444` | High priority, delete actions, errors |
| Surface | `#F8FAFC` | Page background |
| Card | `#FFFFFF` | Metric cards, form containers |
| Border | `#E2E8F0` | Dividers, card outlines |
| Text Primary | `#1E293B` | Headings, labels |
| Text Muted | `#64748B` | Sub-labels, help text |

#### Typography

- **Headings:** Use `st.title()`, `st.header()`, `st.subheader()` — never plain markdown headers
- **Body:** Use `st.write()` or `st.markdown()`
- **Monospace / Code:** Use `st.code()` only for technical content
- Keep font scale consistent: Title → Header → Subheader → Body → Caption

#### Status Badges (use HTML in `st.markdown`)

```python
STATUS_COLORS = {
    "todo":        ("🔵", "#EFF6FF", "#1D4ED8"),   # Blue
    "in_progress": ("🟡", "#FFFBEB", "#92400E"),   # Amber
    "done":        ("🟢", "#F0FDF4", "#166534"),   # Green
}

PRIORITY_COLORS = {
    "low":    ("⬇️", "#F0FDF4", "#166534"),  # Green
    "medium": ("➡️", "#FFFBEB", "#92400E"),  # Amber
    "high":   ("⬆️", "#FEF2F2", "#991B1B"),  # Red
}

def badge(label: str, bg: str, color: str) -> str:
    return (
        f'<span style="background:{bg};color:{color};padding:3px 10px;'
        f'border-radius:12px;font-size:12px;font-weight:600;">{label}</span>'
    )
```

### 9.2 App Pages / Sections

The app must have a **sidebar navigation** with 4 sections:

```
📊 Dashboard
📋 All Tasks
➕ New Task
📖 API Docs
```

---

### 9.3 Page 1: Dashboard (`📊 Dashboard`)

**Layout:**

```
┌─────────────────────────────────────────────────────────────────────┐
│  📋 Task Tracker                                     [Refresh ↻]    │
│  Your personal productivity command center                          │
├──────────────┬──────────────┬──────────────┬──────────────┬─────────┤
│  📌 Total    │  📝 To Do    │  🔄 In Prog. │  ✅ Done     │ ⚠️ OVR  │
│     12       │      5       │      3       │      4       │    2    │
│  All Tasks   │  Not started │  In progress │  Completed   │ Overdue │
├──────────────┴──────────────┴──────────────┴──────────────┴─────────┤
│                                                                       │
│  📈 Task Progress                    🎯 Priority Breakdown           │
│  [Horizontal bar chart:              [Donut chart:                   │
│   Done vs In Progress vs Todo]        High / Medium / Low]           │
│                                                                       │
├───────────────────────────────────────────────────────────────────────┤
│  🚨 Overdue Tasks                                                     │
│  [Table with red highlight — overdue tasks that are not done]        │
│                                                                       │
│  ⏰ Upcoming Due Dates (Next 7 days)                                  │
│  [Compact task list sorted by due_date ascending]                    │
└───────────────────────────────────────────────────────────────────────┘
```

**Implementation Notes:**
- Use `st.metric()` for the 5 stat cards with delta values where meaningful
- Use `st.columns(5)` for the metric row — one metric per column
- Use `st.progress()` to show completion percentage visually
- Use Streamlit-native chart (`st.bar_chart`) for the progress chart
- Highlight overdue tasks in red using `st.dataframe` with custom styling or HTML table
- Add a `🔄 Refresh` button in the top-right using columns

---

### 9.4 Page 2: All Tasks (`📋 All Tasks`)

**Layout:**

```
┌─────────────────────────────────────────────────────────────────────┐
│  🔍 Filters                                                          │
│  [Search input]  [Status dropdown]  [Priority dropdown]  [Clear ✕]  │
├─────────────────────────────────────────────────────────────────────┤
│  Showing 12 tasks                           [Sort: Newest First ▼]  │
├─────────────────────────────────────────────────────────────────────┤
│ ┌─────────────────────────────────────────────────────────────────┐ │
│ │ # │ Title        │ Status  │ Priority │ Due Date  │ Actions     │ │
│ ├───┼──────────────┼─────────┼──────────┼───────────┼─────────────┤ │
│ │ 1 │ Design DB... │ 🟢 Done │ ⬆️ High  │ Jun 30    │ ✏️  🗑️     │ │
│ │ 2 │ Write tests  │ 🔵 Todo │ ➡️ Med   │ Jul 15    │ ✏️  🗑️     │ │
│ └─────────────────────────────────────────────────────────────────┘ │
│  [← Prev]   Page 1 of 2   [Next →]                                  │
└─────────────────────────────────────────────────────────────────────┘
```

**Implementation Notes:**

- **Filters** use `st.columns([3, 2, 2, 1])` layout
- **Search box:** `st.text_input("🔍 Search tasks...", placeholder="Type to search title or description")`
- **Status filter:** `st.selectbox("Status", ["All", "To Do", "In Progress", "Done"])`
- **Priority filter:** `st.selectbox("Priority", ["All", "High", "Medium", "Low"])`
- **Clear button:** Resets all filter session state keys
- Build the task table using `st.markdown()` with an HTML `<table>` tag for full styling control (status/priority badges look much better this way than default DataFrames)
- **Edit button (✏️):** Opens an `st.expander` or `st.popover` inline below the row with a pre-filled edit form — do NOT navigate to a new page
- **Delete button (🗑️):** Shows a confirmation prompt using `st.warning` + a `Confirm Delete` button before calling the API
- Use `st.session_state` for filter values and pagination state

---

### 9.5 Page 3: New Task (`➕ New Task`)

**Layout:**

```
┌─────────────────────────────────────────────────────────────────────┐
│  ➕ Create New Task                                                  │
│                                                                      │
│  Task Title *                                                        │
│  [___________________________________]                               │
│                                                                      │
│  Description                                                         │
│  [___________________________________]                               │
│  [___________________________________]  (textarea)                   │
│                                                                      │
│  ┌─────────────────────┐  ┌─────────────────────┐                   │
│  │ Status              │  │ Priority             │                   │
│  │ [To Do          ▼]  │  │ [Medium          ▼]  │                   │
│  └─────────────────────┘  └─────────────────────┘                   │
│                                                                      │
│  Due Date (Optional)                                                 │
│  [📅 Pick a date...]                                                 │
│                                                                      │
│  [          ✅ Create Task          ]  [Reset Form]                  │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

**Implementation Notes:**
- Wrap everything in `with st.form("create_task_form"):` for clean submission
- Use `st.text_input` for title — show character counter (e.g., `42/200`)
- Use `st.text_area` for description — `height=120`
- Use `st.columns(2)` for Status and Priority side by side
- Use `st.date_input` for due date — set `min_value=date.today()`
- On submit: call `POST /tasks`, show `st.success("✅ Task created successfully!")` on success, `st.error(...)` on failure
- Validate client-side: title must not be empty before calling API
- After successful creation, show a clickable link or button: `"View in All Tasks →"`

---

### 9.6 Page 4: API Docs (`📖 API Docs`)

A simple informational page:

```
┌─────────────────────────────────────────────────────────────────────┐
│  📖 API Documentation                                                │
│                                                                      │
│  The Task Tracker REST API is fully documented with Swagger UI.     │
│                                                                      │
│  [🔗 Open Interactive API Docs (Swagger)]                            │
│  → http://127.0.0.1:8000/docs                                       │
│                                                                      │
│  [🔗 Open ReDoc Documentation]                                       │
│  → http://127.0.0.1:8000/redoc                                      │
│                                                                      │
│  ── Quick Endpoint Reference ──────────────────────────────         │
│  GET    /tasks              List all tasks                           │
│  POST   /tasks              Create a new task                        │
│  GET    /tasks/{id}         Get a specific task                      │
│  PUT    /tasks/{id}         Update a task                            │
│  DELETE /tasks/{id}         Delete a task                            │
│  GET    /tasks/stats        Get task statistics                      │
└─────────────────────────────────────────────────────────────────────┘
```

### 9.7 Sidebar Design

```python
# Sidebar structure
with st.sidebar:
    st.image("logo.png", width=60)     # Or use an emoji header
    st.title("📋 Task Tracker")
    st.caption("Productivity. Simplified.")
    st.divider()
    
    page = st.radio(
        "Navigate",
        ["📊 Dashboard", "📋 All Tasks", "➕ New Task", "📖 API Docs"],
        label_visibility="collapsed"
    )
    
    st.divider()
    st.caption("v1.0.0 · FastAPI + SQLite")
```

### 9.8 Streamlit Custom CSS

Apply this global CSS at the top of `app.py` to polish the default Streamlit look:

```python
st.markdown("""
<style>
/* Hide Streamlit default hamburger menu and footer */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

/* Metric card styling */
[data-testid="metric-container"] {
    background-color: #ffffff;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 16px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}

/* Primary button override */
.stButton > button[kind="primary"] {
    background-color: #4F46E5;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    padding: 10px 24px;
}
.stButton > button[kind="primary"]:hover {
    background-color: #3730A3;
}

/* Sidebar background */
[data-testid="stSidebar"] {
    background-color: #1E293B;
}
[data-testid="stSidebar"] * {
    color: #E2E8F0 !important;
}

/* Form container */
[data-testid="stForm"] {
    background: #ffffff;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 24px;
}

/* Input fields */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    border-radius: 8px;
    border: 1px solid #CBD5E1;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #4F46E5;
    box-shadow: 0 0 0 2px rgba(79,70,229,0.1);
}

/* Divider */
hr {
    border-color: #E2E8F0;
}
</style>
""", unsafe_allow_html=True)
```

### 9.9 UX Rules — Must Follow

| Rule | Detail |
|---|---|
| **Loading states** | Always show `st.spinner("Loading...")` during API calls |
| **Success feedback** | Use `st.success()` with an emoji and clear message |
| **Error feedback** | Use `st.error()` with the exact API error message |
| **Confirmation dialogs** | Never delete without showing a confirmation warning first |
| **Empty states** | If no tasks exist or no results match filters, show a helpful message like `"No tasks found. Create your first task →"` |
| **No silent failures** | Every API call must have a try/except with user-visible error |
| **Session state** | Store filter values, page numbers in `st.session_state` — not local variables |
| **Responsive layout** | Use `st.columns()` for side-by-side elements — never hard-code widths |
| **Consistent terminology** | Use "task" everywhere — not "item", "todo", "ticket" |
| **Date formatting** | Display as `"Jun 30, 2024"` — not raw `"2024-06-30"` |

---

## 10. Code Quality Standards

### Python Style

- Follow **PEP 8** strictly — use a linter (flake8 or ruff)
- Max line length: **100 characters**
- All functions must have **docstrings**
- All async functions must use **`async def`** and `await`
- No hardcoded strings — use constants or the `.env` config

### Naming Conventions

| Element | Convention | Example |
|---|---|---|
| Functions | `snake_case` | `get_all_tasks()` |
| Classes | `PascalCase` | `TaskCreate`, `TaskOut` |
| Constants | `UPPER_SNAKE` | `DATABASE_URL` |
| Route files | `snake_case` | `tasks.py` |
| Variables | `snake_case` | `task_id`, `db_session` |

### Docstring Format

```python
async def update_task(db: AsyncSession, task_id: int, task_data: TaskUpdate) -> Task:
    """
    Update an existing task with partial data.

    Args:
        db: The async database session.
        task_id: The ID of the task to update.
        task_data: A TaskUpdate schema with fields to change.

    Returns:
        The updated Task ORM object.

    Raises:
        HTTPException 404: If no task with the given ID exists.
    """
```

### Async Pattern (ALWAYS use async for DB calls)

```python
# ✅ Correct — async with SQLAlchemy 2.0
async def get_all_tasks(db: AsyncSession, status: str = None) -> list[Task]:
    query = select(Task)
    if status:
        query = query.where(Task.status == status)
    result = await db.execute(query)
    return result.scalars().all()

# ❌ Wrong — sync call blocks the server
def get_all_tasks(db: Session) -> list[Task]:
    return db.query(Task).all()
```

### Dependency Injection (DB Session)

```python
# backend/database.py
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise

# In routes — use Depends(get_db)
@router.get("/tasks", response_model=list[TaskOut])
async def list_tasks(db: AsyncSession = Depends(get_db)):
    return await crud.get_all_tasks(db)
```

### CORS Configuration (`main.py`)

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### API Metadata for Swagger

```python
app = FastAPI(
    title="Task Tracker API",
    description="A clean REST API for managing tasks. Built with FastAPI + SQLite.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)
```

---

## 11. Setup & Run Instructions

### Step 1: Clone and enter the project

```bash
git clone <repo-url>
cd task-tracker
```

### Step 2: Create and activate virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Setup environment variables

```bash
cp .env.example .env
# Edit .env if needed (defaults work out of the box)
```

### Step 5: Run the FastAPI backend

```bash
# From project root
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Backend is live at: `http://127.0.0.1:8000`  
Swagger docs at: `http://127.0.0.1:8000/docs`

### Step 6: Run the Streamlit frontend

Open a new terminal (keep the backend running):

```bash
streamlit run frontend/app.py --server.port 8501
```

Frontend is live at: `http://localhost:8501`

### Step 7: Database

The SQLite database (`tasks.db`) is created automatically the first time the backend starts — no manual setup required.

---

## 12. Dependencies (`requirements.txt`)

```txt
# Web Framework
fastapi==0.111.0
uvicorn[standard]==0.29.0

# Database
sqlalchemy==2.0.30
aiosqlite==0.20.0

# Validation
pydantic==2.7.1
pydantic-settings==2.2.1

# Frontend
streamlit==1.35.0
httpx==0.27.0

# Config
python-dotenv==1.0.1
```

---

## ✅ Final Checklist for Developer (Antigravity)

Before considering the project complete, verify all of the following:

### Backend
- [ ] FastAPI app starts without errors on port 8000
- [ ] All 6 endpoints work correctly (test via Swagger at `/docs`)
- [ ] Database is created automatically on first run
- [ ] Async sessions used everywhere — no sync DB calls
- [ ] 404 errors return the correct JSON format
- [ ] Validation errors (422) handled by Pydantic automatically
- [ ] CORS middleware configured
- [ ] All environment variables loaded from `.env`
- [ ] No hardcoded values in code
- [ ] All functions have docstrings

### Frontend (Streamlit)
- [ ] 4 navigation pages work (Dashboard, All Tasks, New Task, API Docs)
- [ ] Dashboard shows 5 metric cards with correct counts
- [ ] Dashboard shows progress and priority charts
- [ ] Overdue and upcoming tasks sections render correctly
- [ ] All Tasks page: filters (search, status, priority) work correctly
- [ ] Edit inline (expand/popover) works and pre-fills existing data
- [ ] Delete shows a confirmation before calling API
- [ ] New Task form validates client-side (title not empty)
- [ ] All API calls wrapped in try/except with user-visible feedback
- [ ] Loading spinners shown during all API calls
- [ ] Empty state messages show when no results
- [ ] Custom CSS applied (sidebar color, metric cards, buttons)
- [ ] Status and priority badges display with correct colors
- [ ] Date displayed in human-readable format

### General
- [ ] `.env.example` committed (not `.env`)
- [ ] `tasks.db` in `.gitignore`
- [ ] `__pycache__` and `.venv` in `.gitignore`
- [ ] `README.md` has full setup instructions
- [ ] `requirements.txt` has pinned versions

---

*Specification prepared by Nisarg Parmar (Mike) · Task Tracker v1.0.0*
