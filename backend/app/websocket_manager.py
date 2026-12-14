"""WebSocket connection manager for real-time audio streaming.

This module manages WebSocket connections for real-time audio analysis.
It handles connection lifecycle, session management, and message routing.
"""
from __future__ import annotations
import logging
import json
import uuid
from typing import Dict, Set, Optional
from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections for real-time audio streaming."""

    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.session_to_connection: Dict[str, str] = {}

    async def connect(self, websocket: WebSocket, session_id: Optional[str] = None) -> str:
        """Accept a WebSocket connection and register it.

        Args:
            websocket: The WebSocket connection
            session_id: Optional session ID to associate with the connection

        Returns:
            The connection ID
        """
        await websocket.accept()
        connection_id = str(uuid.uuid4())
        self.active_connections[connection_id] = websocket

        if session_id:
            self.session_to_connection[session_id] = connection_id

        logger.info(f"WebSocket connected: {connection_id} (session: {session_id})")
        return connection_id

    def disconnect(self, connection_id: str) -> None:
        """Remove a WebSocket connection.

        Args:
            connection_id: The connection ID to remove
        """
        if connection_id in self.active_connections:
            # Remove session mapping
            session_id = self.get_session_id(connection_id)
            if session_id and session_id in self.session_to_connection:
                del self.session_to_connection[session_id]

            # Remove connection
            del self.active_connections[connection_id]
            logger.info(f"WebSocket disconnected: {connection_id}")

    def get_session_id(self, connection_id: str) -> Optional[str]:
        """Get the session ID associated with a connection.

        Args:
            connection_id: The connection ID

        Returns:
            The session ID or None
        """
        for session_id, conn_id in self.session_to_connection.items():
            if conn_id == connection_id:
                return session_id
        return None

    def get_connection_by_session(self, session_id: str) -> Optional[WebSocket]:
        """Get a WebSocket connection by session ID.

        Args:
            session_id: The session ID

        Returns:
            The WebSocket connection or None
        """
        connection_id = self.session_to_connection.get(session_id)
        return self.active_connections.get(connection_id) if connection_id else None

    async def send_personal_message(self, message: dict, connection_id: str) -> bool:
        """Send a message to a specific connection.

        Args:
            message: The message dictionary to send
            connection_id: The connection ID

        Returns:
            True if successful, False otherwise
        """
        websocket = self.active_connections.get(connection_id)
        if websocket:
            try:
                await websocket.send_json(message)
                return True
            except Exception as e:
                logger.error(f"Error sending message to {connection_id}: {e}")
                self.disconnect(connection_id)
                return False
        return False

    async def send_to_session(self, message: dict, session_id: str) -> bool:
        """Send a message to a connection by session ID.

        Args:
            message: The message dictionary to send
            session_id: The session ID

        Returns:
            True if successful, False otherwise
        """
        websocket = self.get_connection_by_session(session_id)
        if websocket:
            try:
                await websocket.send_json(message)
                return True
            except Exception as e:
                logger.error(f"Error sending message to session {session_id}: {e}")
                return False
        return False

    async def broadcast(self, message: dict) -> None:
        """Broadcast a message to all active connections.

        Args:
            message: The message dictionary to broadcast
        """
        disconnected = []
        for connection_id, websocket in self.active_connections.items():
            try:
                await websocket.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to {connection_id}: {e}")
                disconnected.append(connection_id)

        # Clean up disconnected connections
        for connection_id in disconnected:
            self.disconnect(connection_id)

    def get_active_connections_count(self) -> int:
        """Get the number of active connections.

        Returns:
            Number of active connections
        """
        return len(self.active_connections)

    def get_active_sessions(self) -> Set[str]:
        """Get the set of active session IDs.

        Returns:
            Set of active session IDs
        """
        return set(self.session_to_connection.keys())


# Global connection manager instance
manager = ConnectionManager()
