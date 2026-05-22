from fastapi import Header, HTTPException, status, Depends
from typing import Optional
from app.schemas import User
from app.storage import task_storage

async def get_current_user(
    x_user_id: Optional[str] = Header(None, alias="X-User-Id"),
    x_user_role: Optional[str] = Header("user", alias="X-User-Role")
) -> User:
    """Зависимость для получения текущего пользователя из заголовков"""
    if x_user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-User-Id header is required"
        )
    
    try:
        user_id = int(x_user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-User-Id must be an integer"
        )
    
    return User(id=user_id, role=x_user_role)

async def require_admin(current_user: User = Depends(get_current_user)):
    """Зависимость для проверки прав администратора"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user

def get_storage():
    """Зависимость для получения хранилища задач"""
    from app.storage import task_storage
    return task_storage