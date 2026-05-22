import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.storage import task_storage

client = TestClient(app)

@pytest.fixture
def clean_storage():
    """Очистка хранилища перед каждым тестом"""
    task_storage.clear()
    yield
    task_storage.clear()

def test_create_task_success(clean_storage):
    """Успешное создание задачи"""
    response = client.post(
        "/tasks/",
        json={
            "title": "Test Task",
            "description": "Test Description",
            "status": "todo",
            "priority": 3
        },
        headers={"X-User-Id": "10"}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["owner_id"] == 10
    assert "id" in data

def test_create_task_invalid_title(clean_storage):
    """Ошибка 422 при коротком названии"""
    response = client.post(
        "/tasks/",
        json={
            "title": "ab",
            "description": "Test",
            "status": "todo",
            "priority": 3
        },
        headers={"X-User-Id": "10"}
    )
    
    assert response.status_code == 422

def test_create_task_no_user_id(clean_storage):
    """Ошибка 401 без заголовка X-User-Id"""
    response = client.post(
        "/tasks/",
        json={
            "title": "Test Task",
            "description": "Test",
            "status": "todo",
            "priority": 3
        }
    )
    
    assert response.status_code == 401

def test_user_sees_only_own_tasks(clean_storage):
    """Пользователь видит только свои задачи"""
    # Создаем задачи для разных пользователей
    client.post("/tasks/", json={"title": "Task 1", "priority": 3}, headers={"X-User-Id": "10"})
    client.post("/tasks/", json={"title": "Task 2", "priority": 3}, headers={"X-User-Id": "10"})
    client.post("/tasks/", json={"title": "Task 3", "priority": 3}, headers={"X-User-Id": "20"})
    
    response = client.get("/tasks/", headers={"X-User-Id": "10"})
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) == 2

def test_filter_tasks_by_status(clean_storage):
    """Фильтрация задач по статусу"""
    client.post("/tasks/", json={"title": "Todo Task", "status": "todo", "priority": 3}, headers={"X-User-Id": "10"})
    client.post("/tasks/", json={"title": "Done Task", "status": "done", "priority": 3}, headers={"X-User-Id": "10"})
    
    response = client.get("/tasks/?status=todo", headers={"X-User-Id": "10"})
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["status"] == "todo"

def test_filter_tasks_by_priority(clean_storage):
    """Фильтрация задач по минимальному приоритету"""
    client.post("/tasks/", json={"title": "Low priority", "priority": 2}, headers={"X-User-Id": "10"})
    client.post("/tasks/", json={"title": "High priority", "priority": 4}, headers={"X-User-Id": "10"})
    
    response = client.get("/tasks/?min_priority=3", headers={"X-User-Id": "10"})
    tasks = response.json()
    assert len(tasks) == 1
    assert tasks[0]["priority"] == 4

def test_update_task_status(clean_storage):
    """Успешное изменение статуса задачи"""
    create_response = client.post(
        "/tasks/",
        json={"title": "Test Task", "priority": 3, "status": "todo"},
        headers={"X-User-Id": "10"}
    )
    task_id = create_response.json()["id"]
    
    response = client.patch(
        f"/tasks/{task_id}/status",
        json={"status": "done"},
        headers={"X-User-Id": "10"}
    )
    
    assert response.status_code == 200
    assert response.json()["status"] == "done"

def test_get_nonexistent_task(clean_storage):
    """Ошибка 404 при обращении к несуществующей задаче"""
    response = client.get("/tasks/99999", headers={"X-User-Id": "10"})
    assert response.status_code == 404

def test_access_others_task(clean_storage):
    """Ошибка 404 при обращении к чужой задаче"""
    create_response = client.post(
        "/tasks/",
        json={"title": "Test Task", "priority": 3},
        headers={"X-User-Id": "10"}
    )
    task_id = create_response.json()["id"]
    
    response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "20"})
    assert response.status_code == 404

def test_delete_task_success(clean_storage):
    """Успешное удаление задачи"""
    create_response = client.post(
        "/tasks/",
        json={"title": "Test Task", "priority": 3},
        headers={"X-User-Id": "10"}
    )
    task_id = create_response.json()["id"]  # Исправлено: была пропущена скобка [ и кавычки
    
    response = client.delete(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert response.status_code == 204
    
    # Проверяем, что задача удалена
    get_response = client.get(f"/tasks/{task_id}", headers={"X-User-Id": "10"})
    assert get_response.status_code == 404