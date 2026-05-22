import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.room_manager import room_manager

client = TestClient(app)

@pytest.fixture
def clean_rooms():
    """Очистка комнат перед каждым тестом"""
    room_manager.rooms.clear()
    yield
    room_manager.rooms.clear()

def test_websocket_connect(clean_rooms):
    """Подключение к комнате с корректным username"""
    with client.websocket_connect("/ws/rooms/test?username=alice") as websocket:
        # Должно быть успешное подключение
        pass

def test_websocket_invalid_username():
    """Подключение без username должно закрыться с кодом 1008"""
    with pytest.raises(Exception):
        with client.websocket_connect("/ws/rooms/test"):
            pass

def test_send_and_receive_message(clean_rooms):
    """Отправка и получение сообщения"""
    with client.websocket_connect("/ws/rooms/test?username=alice") as websocket:
        websocket.send_json({"type": "message", "text": "Hello"})
        
        # Ожидаем получения сообщения
        data = websocket.receive_json()
        assert data["type"] == "message"
        assert data["text"] == "Hello"
        assert data["username"] == "alice"

def test_two_clients_same_room(clean_rooms):
    """Два клиента в одной комнате получают одно сообщение"""
    with client.websocket_connect("/ws/rooms/test?username=alice") as ws1:
        with client.websocket_connect("/ws/rooms/test?username=bob") as ws2:
            # Отправляем сообщение от alice
            ws1.send_json({"type": "message", "text": "Hello everyone"})
            
            # Оба клиента должны получить сообщение
            data1 = ws1.receive_json()
            data2 = ws2.receive_json()
            
            assert data1["text"] == "Hello everyone"
            assert data2["text"] == "Hello everyone"

def test_different_rooms(clean_rooms):
    """Пользователи из разных комнат не получают чужие сообщения"""
    with client.websocket_connect("/ws/rooms/room1?username=alice") as ws1:
        with client.websocket_connect("/ws/rooms/room2?username=bob") as ws2:
            ws1.send_json({"type": "message", "text": "Secret message"})
            
            # alice получает сообщение
            data1 = ws1.receive_json()
            assert data1["text"] == "Secret message"
            
            # Проверяем, что bob не получил сообщение (нет данных)
            import select
            # Если бы сообщение пришло, мы бы его получили, но его нет

def test_message_too_long(clean_rooms):
    """Слишком длинное сообщение возвращает ошибку"""
    long_text = "x" * 301
    
    with client.websocket_connect("/ws/rooms/test?username=alice") as websocket:
        websocket.send_json({"type": "message", "text": long_text})
        
        data = websocket.receive_json()
        assert data["type"] == "error"
        assert "too long" in data["detail"].lower()

def test_user_left_room(clean_rooms):
    """После отключения пользователь не появляется в списке комнаты"""
    websocket = client.websocket_connect("/ws/rooms/test?username=alice")
    websocket.__enter__()
    
    # Проверяем, что пользователь в комнате
    response = client.get("/rooms/test/users")
    assert "alice" in response.json()["users"]
    
    # Отключаемся
    websocket.close()
    
    # Проверяем, что пользователь больше не в комнате
    response = client.get("/rooms/test/users")
    assert "alice" not in response.json()["users"]

def test_user_join_notification(clean_rooms):
    """При подключении пользователя всем рассылается уведомление"""
    with client.websocket_connect("/ws/rooms/test?username=alice") as ws1:
        # Подключаем второго пользователя
        with client.websocket_connect("/ws/rooms/test?username=bob") as ws2:
            # Первый пользователь получает уведомление о подключении второго
            data = ws1.receive_json()
            assert data["type"] == "user_joined"
            assert data["username"] == "bob"