"""
FastAPI WebSocket Server - Conecta frontend con audio pipeline
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Any, Optional
import asyncio
import json
import threading
import logging
from datetime import datetime
import queue
import sys
import os

# Añadir directorio raíz al path para importar módulos
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from STT_voice_interface import LiveWhisper

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s - %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)

# FastAPI app
app = FastAPI(title="Voice Assistant WebSocket Server")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ConnectionManager:
    """Gestiona conexiones WebSocket"""

    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        async with self.lock:
            self.active_connections.append(websocket)
        logger.info(f"Cliente conectado. Total: {len(self.active_connections)}")

    async def disconnect(self, websocket: WebSocket):
        async with self.lock:
            if websocket in self.active_connections:
                self.active_connections.remove(websocket)
        logger.info(f"Cliente desconectado. Total: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        if not self.active_connections:
            return

        message_json = json.dumps(message)
        disconnected = []

        async with self.lock:
            for connection in self.active_connections:
                try:
                    await connection.send_text(message_json)
                except Exception as e:
                    logger.error(f"Error enviando a cliente: {e}")
                    disconnected.append(connection)

            for conn in disconnected:
                if conn in self.active_connections:
                    self.active_connections.remove(conn)


# Globals
manager = ConnectionManager()
audio_pipeline: Optional[LiveWhisper] = None
pipeline_thread: Optional[threading.Thread] = None
message_queue = queue.Queue()


def pipeline_event_callback(stage: str, data: Dict[str, Any]):
    """Callback del audio pipeline - encola eventos para broadcast"""
    message = {
        "stage": stage,
        "timestamp": data.get("timestamp", int(datetime.now().timestamp() * 1000)),
        "data": data
    }
    message_queue.put(message)


def start_audio_pipeline():
    """Inicia el audio pipeline"""
    global audio_pipeline
    logger.info("🎤 Iniciando Audio Pipeline...")

    try:
        audio_pipeline = LiveWhisper(
            whisper_model="base",
            event_callback=pipeline_event_callback
        )
        audio_pipeline.start()
    except Exception as e:
        logger.error(f"❌ Error en audio pipeline: {e}")


async def broadcast_messages():
    """Tarea background que consume mensajes y los broadcaste"""
    while True:
        try:
            message = message_queue.get_nowait()
            await manager.broadcast(message)
        except queue.Empty:
            await asyncio.sleep(0.01)
        except Exception as e:
            logger.error(f"Error broadcasting: {e}")
            await asyncio.sleep(0.1)


@app.get("/")
async def root():
    """Health check"""
    return {
        "status": "online",
        "connected_clients": len(manager.active_connections),
        "pipeline_stage": audio_pipeline.current_stage if audio_pipeline else "not_initialized"
    }


@app.websocket("/pipeline")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint para comunicación en tiempo real"""
    await manager.connect(websocket)

    try:
        # Enviar estado inicial
        initial_state = {
            "stage": audio_pipeline.current_stage if audio_pipeline else "idle",
            "timestamp": int(datetime.now().timestamp() * 1000),
            "data": {"message": "Conectado al servidor"}
        }
        await websocket.send_json(initial_state)

        # Mantener conexión abierta
        while True:
            data = await websocket.receive_text()
            logger.info(f"📨 Mensaje del cliente: {data}")

    except WebSocketDisconnect:
        await manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"Error en WebSocket: {e}")
        await manager.disconnect(websocket)


@app.on_event("startup")
async def startup_event():
    """Inicializa el servidor"""
    logger.info("🚀 Servidor iniciando")
    logger.info("📡 WebSocket: ws://localhost:8000/pipeline")
    logger.info("🌐 HTTP: http://localhost:8000")

    asyncio.create_task(broadcast_messages())

    global pipeline_thread
    pipeline_thread = threading.Thread(target=start_audio_pipeline, daemon=True)
    pipeline_thread.start()

    logger.info("✅ Servidor listo")


@app.on_event("shutdown")
async def shutdown_event():
    """Limpieza al detener el servidor"""
    logger.info("🛑 Servidor deteniendo...")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, log_level="info")
