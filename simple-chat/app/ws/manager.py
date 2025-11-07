from typing import Dict, Set
from fastapi import WebSocket
import asyncio

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.rooms: Dict[str, Set[str]] = {}
        self.lock = asyncio.Lock()

    async def connect(self, user_id: str, websocket: WebSocket):
        await websocket.accept()
        async with self.lock:
            self.active_connections[user_id] = websocket

    async def disconnect(self, user_id: str):
        async with self.lock:
            self.active_connections.pop(user_id, None)
            for room in list(self.rooms):
                self.rooms[room].discard(user_id)
                if not self.rooms[room]:
                    self.rooms.pop(room, None)

    async def join_room(self, user_id: str, room: str):
        async with self.lock:
            self.rooms.setdefault(room, set()).add(user_id)

    async def leave_room(self, user_id: str, room: str):
        async with self.lock:
            if room in self.rooms:
                self.rooms[room].discard(user_id)

    async def send_personal_message(self, message: dict, user_id: str):
        ws = self.active_connections.get(user_id)
        if ws:
            await ws.send_json(message)

    async def broadcast_room(self, room: str, message: dict):
        users = list(self.rooms.get(room, []))
        for uid in users:
            ws = self.active_connections.get(uid)
            if ws:
                await ws.send_json(message)
