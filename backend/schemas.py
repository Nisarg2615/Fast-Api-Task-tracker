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
