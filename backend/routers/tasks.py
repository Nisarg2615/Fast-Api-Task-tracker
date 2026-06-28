from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from backend.database import get_db
from backend.schemas import TaskOut, TaskCreate, TaskUpdate, TaskStats
from backend import crud

router = APIRouter(prefix="/tasks", tags=["Tasks"])

@router.get("/stats", response_model=TaskStats)
async def get_stats(db: AsyncSession = Depends(get_db)):
    """Get task statistics."""
    return await crud.get_task_stats(db)

@router.get("", response_model=List[TaskOut])
async def list_tasks(
    status: Optional[str] = Query(None, description="Filter by status"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    search: Optional[str] = Query(None, description="Search in title/description"),
    skip: int = Query(0, description="Pagination offset"),
    limit: int = Query(100, description="Max items to return"),
    db: AsyncSession = Depends(get_db)
):
    """List all tasks with optional filters."""
    return await crud.get_all_tasks(db, status=status, priority=priority, search=search, skip=skip, limit=limit)

@router.post("", response_model=TaskOut, status_code=201)
async def create_task(task: TaskCreate, db: AsyncSession = Depends(get_db)):
    """Create a new task."""
    return await crud.create_task(db, task)

@router.get("/{task_id}", response_model=TaskOut)
async def get_task(task_id: int, db: AsyncSession = Depends(get_db)):
    """Get a single task by ID."""
    return await crud.get_task(db, task_id)

@router.put("/{task_id}", response_model=TaskOut)
async def update_task(task_id: int, task: TaskUpdate, db: AsyncSession = Depends(get_db)):
    """Update a task (partial update supported)."""
    return await crud.update_task(db, task_id, task)

@router.delete("/{task_id}")
async def delete_task(task_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a task."""
    return await crud.delete_task(db, task_id)
