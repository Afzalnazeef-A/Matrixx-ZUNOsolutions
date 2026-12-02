import json
from typing import Any
from fastapi import WebSocket
from app.utils.logger import get_logger

logger = get_logger("matrixx.ws")


class AlertConnectionManager:
    def __init__(self) -> None:
        self.active_connections: list[tuple[WebSocket, int]] = []

    async def connect(self, websocket: WebSocket, user_id: int) -> None:
        await websocket.accept()
        self.active_connections.append((websocket, user_id))
        logger.info("WebSocket connected for user_id=%s (total=%s)", user_id, len(self.active_connections))

    def disconnect(self, websocket: WebSocket) -> None:
        self.active_connections = [
            (ws, uid) for (ws, uid) in self.active_connections if ws is not websocket
        ]
        logger.info("WebSocket disconnected (total=%s)", len(self.active_connections))

    async def broadcast_event(self, event_type: str, payload: dict[str, Any]) -> None:
        message = json.dumps({"type": event_type, "data": payload}, default=str)
        dead: list[WebSocket] = []
        for ws, _ in list(self.active_connections):
            try:
                await ws.send_text(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(ws)


ws_manager = AlertConnectionManager()
