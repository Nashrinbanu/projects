# schemas.py
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    assigned_to_id: Optional[int] = None

class TaskUpdateStatus(BaseModel):
    task_id: int
    status: str  # completed, pending, etc.
    completed_by_id: Optional[int] = None

class CompleteTaskRequest(BaseModel):
    completed_task_id: int

class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    status: str
    due_at: Optional[datetime]
    estimated_hours: Optional[int]

    class Config:
        orm_mode = True
