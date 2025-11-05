"""
Inicia el servidor WebSocket del Voice Assistant
Uso: python backend/run.py
"""
import uvicorn

if __name__ == "__main__":
    print("🚀 Voice Assistant Server")
    print("   WebSocket: ws://localhost:8000/pipeline")
    print("   HTTP: http://localhost:8000\n")

    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
