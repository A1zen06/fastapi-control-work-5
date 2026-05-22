from fastapi import FastAPI
from app.routers import tasks, users, admin, websocket
from app.schemas import HealthResponse
import os

app = FastAPI(title="Task Manager API", version="1.0")

# Подключение роутеров
app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(websocket.router)

@app.get("/health", response_model=HealthResponse)
def health_check():
    """Проверка состояния приложения"""
    env = os.getenv("APP_ENV", "development")
    return HealthResponse(status="ok", env=env)

@app.get("/")
def root():
    return {"message": "Task Manager API", "version": "1.0"}