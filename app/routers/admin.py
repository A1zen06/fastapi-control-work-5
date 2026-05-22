from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict
from app.dependencies import require_admin, get_storage
from app.storage import TaskStorage
from app.schemas import User
from collections import Counter

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/stats")
def get_stats(
    admin_user: User = Depends(require_admin),
    storage: TaskStorage = Depends(get_storage)
):
    """Получение статистики по задачам (только для администратора)"""
    all_tasks = storage.get_all_tasks()
    
    status_counts = Counter(task["status"] for task in all_tasks)
    
    return {
        "total_tasks": len(all_tasks),
        "by_status": dict(status_counts)
    }

@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def admin_delete_task(
    task_id: int,
    admin_user: User = Depends(require_admin),
    storage: TaskStorage = Depends(get_storage)
):
    """Удаление любой задачи (только для администратора)"""
    if not storage.delete_task(task_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )