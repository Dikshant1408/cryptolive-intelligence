import asyncio
import json
import logging
from typing import Set, Dict, Any, Optional
from datetime import datetime

import websockets
from websockets.server import WebSocketServerProtocol
from websockets.exceptions import ConnectionClosed

# -------------------------------------------------
# Logging
# -------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("websocket")


# =================================================
# WebSocket Server
# =================================================
class WebSocketServer:
    def __init__(self, host: str = "0.0.0.0", port: int = 8765):
        self.host = host
        self.port = port
        self.clients: Set[WebSocketServerProtocol] = set()
        self.lock = asyncio.Lock()

    async def register_client(self, websocket: WebSocketServerProtocol):
        async with self.lock:
            self.clients.add(websocket)
        logger.info(f"Client connected: {websocket.remote_address} | Total: {len(self.clients)}")

    async def unregister_client(self, websocket: WebSocketServerProtocol):
        async with self.lock:
            self.clients.discard(websocket)
        logger.info(f"Client disconnected: {websocket.remote_address} | Total: {len(self.clients)}")

    async def broadcast_message(self, payload: Dict[str, Any]):
        if not self.clients:
            return

        message = json.dumps(payload)
        dead_clients = set()

        send_tasks = []
        for client in self.clients:
            send_tasks.append(self._safe_send(client, message, dead_clients))

        await asyncio.gather(*send_tasks, return_exceptions=True)

        for client in dead_clients:
            await self.unregister_client(client)

    async def _safe_send(self, client, message, dead_clients):
        try:
            await client.send(message)
        except ConnectionClosed:
            dead_clients.add(client)
        except Exception as exc:
            logger.error(f"Send failed: {exc}")
            dead_clients.add(client)

    async def handle_message(self, websocket: WebSocketServerProtocol, raw_message: str):
        try:
            data = json.loads(raw_message)
        except json.JSONDecodeError:
            await websocket.send(json.dumps({
                "type": "error",
                "message": "Invalid JSON",
                "timestamp": datetime.utcnow().isoformat()
            }))
            return

        logger.info(f"Message from {websocket.remote_address}: {data.get('type')}")

        response = {
            "type": "broadcast",
            "data": data,
            "sender": str(websocket.remote_address),
            "timestamp": datetime.utcnow().isoformat()
        }

        await self.broadcast_message(response)

    async def handle_client(self, websocket: WebSocketServerProtocol):
        await self.register_client(websocket)

        await websocket.send(json.dumps({
            "type": "welcome",
            "message": "Connected to WebSocket server",
            "timestamp": datetime.utcnow().isoformat()
        }))

        try:
            async for message in websocket:
                await self.handle_message(websocket, message)
        except ConnectionClosed:
            pass
        except Exception as exc:
            logger.exception(f"Client handler error: {exc}")
        finally:
            await self.unregister_client(websocket)

    async def start(self):
        logger.info(f"Starting WebSocket server on {self.host}:{self.port}")

        async with websockets.serve(
            self.handle_client,
            self.host,
            self.port,
            ping_interval=20,
            ping_timeout=20
        ):
            logger.info("WebSocket server running")
            await asyncio.Future()  # Run forever

    def run(self):
        try:
            asyncio.run(self.start())
        except KeyboardInterrupt:
            logger.info("WebSocket server stopped")
        except Exception as exc:
            logger.exception(f"Server crash: {exc}")


# =================================================
# WebSocket Client
# =================================================
class WebSocketClient:
    def __init__(self, uri: str = "ws://localhost:8765"):
        self.uri = uri
        self.websocket: Optional[websockets.WebSocketClientProtocol] = None

    async def connect(self) -> bool:
        try:
            self.websocket = await websockets.connect(self.uri)
            logger.info(f"Connected to {self.uri}")
            return True
        except Exception as exc:
            logger.error(f"Connection failed: {exc}")
            return False

    async def disconnect(self):
        if self.websocket:
            await self.websocket.close()
            logger.info("Disconnected")

    async def send_message(self, payload: Dict[str, Any]):
        if not self.websocket:
            raise RuntimeError("Client not connected")

        await self.websocket.send(json.dumps(payload))

    async def listen(self):
        if not self.websocket:
            raise RuntimeError("Client not connected")

        try:
            async for message in self.websocket:
                yield json.loads(message)
        except ConnectionClosed:
            logger.info("Server closed connection")


# =================================================
# Entry Point
# =================================================
if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "client":

        async def run_client():
            client = WebSocketClient()
            if not await client.connect():
                return

            await client.send_message({
                "type": "test",
                "content": "Hello from client",
                "timestamp": datetime.utcnow().isoformat()
            })

            async for msg in client.listen():
                print("Received:", msg)

        asyncio.run(run_client())

    else:
        WebSocketServer().run()
