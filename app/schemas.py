from pydantic import BaseModel, Field, validator
from typing import Optional, List
from enum import Enum

class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"

# Task schemas
class TaskCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=80)
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.todo
    priority: int = Field(..., ge=1, le=5)

class TaskUpdateStatus(BaseModel):
    status: TaskStatus

class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    status: TaskStatus
    priority: int
    owner_id: int

    class Config:
        from_attributes = True

# User schemas
class User(BaseModel):
    id: int
    role: str

# Health response
class HealthResponse(BaseModel):
    status: str
    env: str

# WebSocket message schemas
class WSMessage(BaseModel):
    type: str
    text: Optional[str] = None
    room_id: Optional[str] = None
    username: Optional[str] = None
    detail: Optional[str] = None