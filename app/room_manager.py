from typing import Dict, Set
from fastapi import WebSocket

class RoomManager:
    def __init__(self):
        self.rooms: Dict[str, Dict[str, WebSocket]] = {}
    
    async def connect(self, room_id: str, username: str, websocket: WebSocket):
        await websocket.accept()
        
        if room_id not in self.rooms:
            self.rooms[room_id] = {}
        
        self.rooms[room_id][username] = websocket
        
        # Сообщаем всем о подключении
        await self.broadcast(room_id, {
            "type": "user_joined",
            "room_id": room_id,
            "username": username
        })
    
    async def disconnect(self, room_id: str, username: str, websocket: WebSocket):
        if room_id in self.rooms and username in self.rooms[room_id]:
            del self.rooms[room_id][username]
            
            # Если комната пуста, удаляем её
            if not self.rooms[room_id]:
                del self.rooms[room_id]
            else:
                # Сообщаем всем об отключении
                await self.broadcast(room_id, {
                    "type": "user_left",
                    "room_id": room_id,
                    "username": username
                })
    
    async def broadcast(self, room_id: str, payload: dict):
        if room_id in self.rooms:
            for username, connection in self.rooms[room_id].items():
                try:
                    await connection.send_json(payload)
                except:
                    pass
    
    def get_users(self, room_id: str) -> list:
        if room_id in self.rooms:
            return list(self.rooms[room_id].keys())
        return []
    
    async def send_to_user(self, room_id: str, username: str, payload: dict):
        if room_id in self.rooms and username in self.rooms[room_id]:
            try:
                await self.rooms[room_id][username].send_json(payload)
            except:
                pass

room_manager = RoomManager()