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
