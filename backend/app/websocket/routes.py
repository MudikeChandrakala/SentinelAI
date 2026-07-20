"""
WebSocket route definitions.

Exposes `/ws/live`, the single real-time channel used by the frontend to
receive live sensor/alert/incident updates. No message producers (agents,
simulation) are wired in yet — this endpoint currently just keeps the
connection alive and echoes a connection-ack payload.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.logger import get_logger
from app.websocket.manager import manager

logger = get_logger(__name__)

router = APIRouter()


@router.websocket("/ws/live")
async def websocket_live(websocket: WebSocket) -> None:
    """Real-time WebSocket channel for live SentinelAI updates."""
    await manager.connect(websocket)
    await manager.send_personal_message(
        {"type": "connection_ack", "message": "Connected to SentinelAI live channel."},
        websocket,
    )

    try:
        while True:
            # Currently just listens for client pings/messages; no
            # server-initiated event stream is wired in yet.
            data = await websocket.receive_text()
            logger.debug("Received WebSocket message: %s", data)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
