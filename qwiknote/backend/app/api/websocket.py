# backend/app/api/websocket.py
from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, Set
import json
import logging
import asyncio
from ..utils.qr_generator import qr_generator
from ..config import settings

logger = logging.getLogger(__name__)

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.note_connections: Dict[str, Set[str]] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info(f"Client {client_id} connected")
    
    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            
        # Remove from note connections
        for note_id in list(self.note_connections.keys()):
            if client_id in self.note_connections[note_id]:
                self.note_connections[note_id].remove(client_id)
                if not self.note_connections[note_id]:
                    del self.note_connections[note_id]
        
        logger.info(f"Client {client_id} disconnected")
    
    async def send_personal_message(self, message: str, client_id: str):
        if client_id in self.active_connections:
            websocket = self.active_connections[client_id]
            try:
                await websocket.send_text(message)
            except Exception as e:
                logger.error(f"Error sending message to {client_id}: {e}")
    
    async def broadcast_to_note(self, note_id: str, message: str):
        if note_id in self.note_connections:
            disconnected_clients = []
            for client_id in self.note_connections[note_id]:
                if client_id in self.active_connections:
                    try:
                        await self.active_connections[client_id].send_text(message)
                    except Exception as e:
                        logger.error(f"Error broadcasting to {client_id}: {e}")
                        disconnected_clients.append(client_id)
            
            # Clean up disconnected clients
            for client_id in disconnected_clients:
                self.disconnect(client_id)
    
    def subscribe_to_note(self, client_id: str, note_id: str):
        if note_id not in self.note_connections:
            self.note_connections[note_id] = set()
        self.note_connections[note_id].add(client_id)
        logger.info(f"Client {client_id} subscribed to note {note_id}")

manager = ConnectionManager()

async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket, client_id)
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            
            try:
                message = json.loads(data)
                message_type = message.get("type")
                
                if message_type == "generate_qr":
                    # Generate QR code for content
                    content = message.get("content", "")
                    note_url = message.get("url", "")
                    
                    if note_url:
                        qr_data = qr_generator.generate_qr_base64(note_url)
                        if qr_data:
                            response = {
                                "type": "qr_update",
                                "qr_data": qr_data,
                                "url": note_url
                            }
                            await manager.send_personal_message(
                                json.dumps(response), 
                                client_id
                            )
                        else:
                            await manager.send_personal_message(
                                json.dumps({"type": "error", "message": "Failed to generate QR code"}),
                                client_id
                            )
                
                elif message_type == "subscribe_note":
                    # Subscribe to updates for a specific note
                    note_id = message.get("note_id")
                    if note_id:
                        manager.subscribe_to_note(client_id, note_id)
                        await manager.send_personal_message(
                            json.dumps({"type": "subscribed", "note_id": note_id}),
                            client_id
                        )
                
                elif message_type == "ping":
                    # Heartbeat
                    await manager.send_personal_message(
                        json.dumps({"type": "pong"}),
                        client_id
                    )
                
            except json.JSONDecodeError:
                await manager.send_personal_message(
                    json.dumps({"type": "error", "message": "Invalid JSON"}),
                    client_id
                )
            except Exception as e:
                logger.error(f"Error processing message: {e}")
                await manager.send_personal_message(
                    json.dumps({"type": "error", "message": "Internal error"}),
                    client_id
                )
    
    except WebSocketDisconnect:
        manager.disconnect(client_id)
    except Exception as e:
        logger.error(f"WebSocket error for {client_id}: {e}")
        manager.disconnect(client_id)