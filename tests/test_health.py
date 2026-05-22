from fastapi.testclient import TestClient
from app.main import app
import os

client = TestClient(app)

def test_health_check():
    """Тест маршрута /health"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "env" in data

def test_health_check_docker_env():
    """Тест health check с переменной окружения"""
    os.environ["APP_ENV"] = "docker"
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["env"] == "docker"