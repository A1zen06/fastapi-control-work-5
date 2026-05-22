import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import task_storage

client = TestClient(app)

@pytest.fixture
def clean_storage():
    task_storage.clear()
    yield
    task_storage.clear()

def test_users_me_returns_current_user():
    """/users/me возвращает текущего пользователя"""
    response = client.get("/users/me", headers={"X-User-Id": "10"})
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 10
    assert data["role"] == "user"

def test_users_me_no_auth():
    """Пользователь без заголовка X-User-Id получает 401"""
    response = client.get("/users/me")
    assert response.status_code == 401

def test_admin_stats_forbidden_for_user():
    """Обычный пользователь получает 403 при обращении к /admin/stats"""
    response = client.get("/admin/stats", headers={"X-User-Id": "10", "X-User-Role": "user"})
    assert response.status_code == 403

def test_admin_stats_success_for_admin(clean_storage):
    """Администратор получает статистику"""
    # Создаем несколько задач
    client.post("/tasks/", json={"title": "Task 1", "status": "todo", "priority": 3}, headers={"X-User-Id": "10"})
    client.post("/tasks/", json={"title": "Task 2", "status": "done", "priority": 3}, headers={"X-User-Id": "10"})
    client.post("/tasks/", json={"title": "Task 3", "status": "todo", "priority": 3}, headers={"X-User-Id": "20"})
    
    response = client.get("/admin/stats", headers={"X-User-Id": "1", "X-User-Role": "admin"})
    assert response.status_code == 200
    data = response.json()
    assert data["total_tasks"] == 3
    assert data["by_status"]["todo"] == 2
    assert data["by_status"]["done"] == 1

def test_regular_user_cannot_delete_others_task(clean_storage):
    """Обычный пользователь не может удалить чужую задачу"""
    # Пользователь 10 создает задачу
    create_response = client.post(
        "/tasks/",
        json={"title": "Task 1", "priority": 3},
        headers={"X-User-Id": "10"}
    )
    task_id = create_response.json()["id"]
    
    # Пользователь 20 пытается удалить
    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "20"})
    assert response.status_code == 404

def test_admin_can_delete_others_task_via_admin(clean_storage):
    """Администратор может удалить чужую задачу через /admin/tasks/{task_id}"""
    # Пользователь 10 создает задачу
    create_response = client.post(
        "/tasks/",
        json={"title": "Task 1", "priority": 3},
        headers={"X-User-Id": "10"}
    )
    task_id = create_response.json()["id"]
    
    # Администратор удаляет
    response = client.delete(
        f"/admin/tasks/{task_id}",
        headers={"X-User-Id": "1", "X-User-Role": "admin"}
    )
    assert response.status_code == 204
    
    # Проверяем, что задача удалена
    check_response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert check_response.status_code == 404

def test_swagger_tags():
    """Проверка, что в Swagger UI есть теги"""
    response = client.get("/openapi.json")
    assert response.status_code == 200
    data = response.json()
    tags = [tag["name"] for tag in data.get("tags", [])]
    assert "tasks" in tags
    assert "users" in tags
    assert "admin" in tags