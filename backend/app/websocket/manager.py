"""
WebSocket connection manager for real-time broadcast to connected clients.

This manager tracks active WebSocket connections and provides helpers to
broadcast JSON-serializable payloads to all connected clients. It contains
no business/agent logic — it is purely transport-layer infrastructure.
"""

import json
from typing import Any, Dict, List

from fastapi import WebSocket

from app.core.logger import get_logger

logger = get_logger(__name__)


class ConnectionManager:
    """Tracks active WebSocket connections and handles broadcast delivery."""

    def __init__(self) -> None:
        self._active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        """Accept a new WebSocket connection and register it."""
        await websocket.accept()
        self._active_connections.append(websocket)
        logger.info(
            "WebSocket connected. Total active connections: %d",
            len(self._active_connections),
        )

    def disconnect(self, websocket: WebSocket) -> None:
        """Remove a WebSocket connection from the active pool."""
        if websocket in self._active_connections:
            self._active_connections.remove(websocket)
        logger.info(
            "WebSocket disconnected. Total active connections: %d",
            len(self._active_connections),
        )

    async def send_personal_message(self, message: Dict[str, Any], websocket: WebSocket) -> None:
        """Send a JSON payload to a single WebSocket connection."""
        await websocket.send_text(json.dumps(message))

    async def broadcast(self, message: Dict[str, Any]) -> None:
        """Broadcast a JSON payload to all currently active connections."""
        payload = json.dumps(message)
        stale_connections: List[WebSocket] = []

        for connection in self._active_connections:
            try:
                await connection.send_text(payload)
            except Exception as exc:  # noqa: BLE001
                logger.warning("Failed to send to a WebSocket client: %s", exc)
                stale_connections.append(connection)

        for stale in stale_connections:
            self.disconnect(stale)

    @property
    def active_connection_count(self) -> int:
        """Return the number of currently active WebSocket connections."""
        return len(self._active_connections)


# Singleton instance shared across the application.
manager = ConnectionManager()
