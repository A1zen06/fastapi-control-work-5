from fastapi import APIRouter, Depends, HTTPException, status
from app.dependencies import get_current_user, get_storage
from app.schemas import User
from app.storage import TaskStorage

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me")
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Получение информации о текущем пользователе"""
    return {
        "id": current_user.id,
        "role": current_user.role
    }

@router.get("/{user_id}")
def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    storage: TaskStorage = Depends(get_storage)
):
    """Получение информации о пользователе (только для администратора)"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    # В реальном приложении здесь был бы запрос к БД
    return {"id": user_id, "role": "user"}