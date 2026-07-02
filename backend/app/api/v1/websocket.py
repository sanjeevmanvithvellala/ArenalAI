import asyncio
import json
import logging
from typing import List, Dict
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

logger = logging.getLogger("ArenalAI.websocket")
router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"New WebSocket client connected. Total clients: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket client disconnected. Total clients: {len(self.active_connections)}")

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                # Remove stale connection
                self.disconnect(connection)

manager = ConnectionManager()

@router.websocket("/live-scores")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # Send initial registration acknowledgement
        await manager.send_personal_message(
            json.dumps({"type": "info", "message": "Connected to ArenalAI Live score updates feed."}),
            websocket
        )
        
        # Keep connection open and listen to messages
        while True:
            data = await websocket.receive_text()
            # If client sends custom query (e.g. subscribe to a match)
            try:
                msg = json.loads(data)
                # Handle client actions if needed
                await websocket.send_text(json.dumps({"type": "ack", "received": msg}))
            except json.JSONDecodeError:
                pass
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        manager.disconnect(websocket)
