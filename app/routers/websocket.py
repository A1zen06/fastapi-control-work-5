from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from app.room_manager import room_manager

router = APIRouter(tags=["websocket"])

@router.websocket("/ws/rooms/{room_id}")
async def websocket_room(
    websocket: WebSocket,
    room_id: str,
    username: str = Query(..., min_length=1)
):
    """WebSocket эндпоинт для чата в комнатах"""
    
    # Проверка username
    if not username or username.strip() == "":
        await websocket.close(code=1008)
        return
    
    try:
        await room_manager.connect(room_id, username, websocket)
        
        while True:
            data = await websocket.receive_json()
            message_type = data.get("type")
            message_text = data.get("text", "")
            
            if message_type == "message":
                # Проверка длины сообщения
                if len(message_text) > 300:
                    await room_manager.send_to_user(room_id, username, {
                        "type": "error",
                        "detail": "Message is too long"
                    })
                else:
                    # Рассылка сообщения всем в комнате
                    await room_manager.broadcast(room_id, {
                        "type": "message",
                        "room_id": room_id,
                        "username": username,
                        "text": message_text
                    })
    
    except WebSocketDisconnect:
        await room_manager.disconnect(room_id, username, websocket)
    
    except Exception as e:
        await room_manager.disconnect(room_id, username, websocket)
        raise e

@router.get("/rooms/{room_id}/users")
def get_room_users(room_id: str):
    """Получение списка пользователей в комнате"""
    return {
        "room_id": room_id,
        "users": room_manager.get_users(room_id)
    }