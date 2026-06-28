from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from datetime import date
from fastapi import HTTPException
from typing import List, Optional

from backend.models import Task
from backend.schemas import TaskCreate, TaskUpdate, TaskStats

async def get_task(db: AsyncSession, task_id: int) -> Task:
    """Get a task by ID."""
    task = await db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task with ID {task_id} not found.")
    return task

async def get_all_tasks(
    db: AsyncSession, 
    status: Optional[str] = None, 
    priority: Optional[str] = None, 
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 100
) -> List[Task]:
    """Get all tasks with optional filtering."""
    query = select(Task)
    
    if status and status.lower() != "all":
        query = query.where(Task.status == status)
    if priority and priority.lower() != "all":
        query = query.where(Task.priority == priority)
    if search:
        search_term = f"%{search}%"
        query = query.where(
            or_(
                Task.title.ilike(search_term),
                Task.description.ilike(search_term)
            )
        )
        
    query = query.order_by(Task.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    return list(result.scalars().all())

async def create_task(db: AsyncSession, task_data: TaskCreate) -> Task:
    """Create a new task."""
    db_task = Task(**task_data.model_dump())
    db.add(db_task)
    await db.commit()
    await db.refresh(db_task)
    return db_task

async def update_task(db: AsyncSession, task_id: int, task_data: TaskUpdate) -> Task:
    """Update an existing task with partial data."""
    db_task = await get_task(db, task_id)
    
    update_data = task_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_task, key, value)
        
    await db.commit()
    await db.refresh(db_task)
    return db_task

async def delete_task(db: AsyncSession, task_id: int) -> dict:
    """Delete a task."""
    db_task = await get_task(db, task_id)
    await db.delete(db_task)
    await db.commit()
    return {"message": f"Task with ID {task_id} has been deleted successfully."}

async def get_task_stats(db: AsyncSession) -> TaskStats:
    """Get statistics for tasks."""
    result = await db.execute(select(Task))
    tasks = list(result.scalars().all())
    
    total = len(tasks)
    todo = sum(1 for t in tasks if t.status == "todo")
    in_progress = sum(1 for t in tasks if t.status == "in_progress")
    done = sum(1 for t in tasks if t.status == "done")
    high_priority = sum(1 for t in tasks if t.priority == "high")
    
    today = date.today()
    overdue = sum(1 for t in tasks if t.due_date and t.due_date < today and t.status != "done")
    
    return TaskStats(
        total=total,
        todo=todo,
        in_progress=in_progress,
        done=done,
        overdue=overdue,
        high_priority=high_priority
    )
