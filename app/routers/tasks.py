from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional
from app.schemas import TaskCreate, TaskResponse, TaskUpdateStatus, TaskStatus
from app.dependencies import get_current_user, get_storage
from app.storage import TaskStorage
from app.schemas import User

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    task_data: TaskCreate,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    """Создание новой задачи"""
    task = storage.create_task(task_data, current_user.id)
    return task

@router.get("/", response_model=list[TaskResponse])
def get_tasks(
    status_filter: Optional[str] = None,
    min_priority: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    """Получение списка задач текущего пользователя с фильтрацией"""
    tasks = storage.get_user_tasks(
        current_user.id,
        status=status_filter,
        min_priority=min_priority
    )
    return tasks

@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    """Получение задачи по ID"""
    task = storage.get_task(task_id)
    
    if not task or task["owner_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    return task

@router.patch("/{task_id}/status", response_model=TaskResponse)
def update_task_status(
    task_id: int,
    update_data: TaskUpdateStatus,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    """Изменение статуса задачи"""
    task = storage.get_task(task_id)
    
    if not task or task["owner_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    updated_task = storage.update_task_status(task_id, update_data.status.value)
    return updated_task

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    """Удаление задачи"""
    task = storage.get_task(task_id)
    
    if not task or task["owner_id"] != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    storage.delete_task(task_id)