# Voice Assistant - Backend Server

Servidor WebSocket FastAPI que conecta el frontend React con el pipeline de audio (STT + TTS).

## Arquitectura

```
┌─────────────────┐         WebSocket          ┌──────────────────┐
│  React Frontend │ ◄──────────────────────────► │  FastAPI Server  │
│  (localhost:5173)│     ws://localhost:8000     │  (localhost:8000)│
└─────────────────┘                              └──────────────────┘
                                                          │
                                                          ▼
                                                  ┌───────────────┐
                                                  │ Audio Pipeline│
                                                  └───────────────┘
                                                          │
                        ┌─────────────────────────────────┼─────────────────────────────┐
                        ▼                                 ▼                             ▼
                ┌──────────────┐                 ┌──────────────┐            ┌─────────────┐
                │ OpenWakeWord │                 │   Whisper    │            │  Piper TTS  │
                │  (Hey Jarvis)│                 │     STT      │            │   (Español) │
                └──────────────┘                 └──────────────┘            └─────────────┘
```

## Componentes

### 1. `server.py` - Servidor FastAPI
- WebSocket endpoint en `/pipeline`
- Gestión de múltiples clientes conectados
- Broadcast de eventos en tiempo real
- Health check endpoints

### 2. `audio_pipeline.py` - Pipeline de Audio
- Coordina Wake Word → STT → TTS
- Emite eventos vía callback
- Maneja estados del pipeline
- Procesamiento de audio en threads separados

### 3. `run.py` - Script de inicio
- Punto de entrada fácil para arrancar el servidor
- Configuración de host/puerto/logging

## Pipeline de Eventos

El servidor envía eventos en tiempo real vía WebSocket:

| Evento | Descripción | Datos |
|--------|-------------|-------|
| `idle` | Esperando wake word | - |
| `wake_word` | Wake word detectada | `confidence`, `scores` |
| `listening` | Escuchando comando | - |
| `transcribing` | Transcribiendo audio | `text`, `is_final` |
| `tts_speaking` | Reproduciendo respuesta | `text` |
| `complete` | Comando completado | - |

### Formato de Mensaje

```json
{
  "stage": "transcribing",
  "timestamp": 1699123456789,
  "data": {
    "text": "enciende la luz",
    "is_final": true
  }
}
```

## Instalación

### 1. Instalar dependencias

```bash
# Desde la raíz del proyecto
pip install -r requirements.txt
pip install -r backend/requirements.txt
```

### 2. Descargar voces de Piper TTS (si no están)

```bash
python download_piper_voices.py
```

Selecciona al menos una voz en español (recomendada: `es_ES-davefx-medium`).

## Uso

### Opción 1: Script de inicio (Recomendado)

```bash
# Desde la raíz del proyecto
python backend/run.py
```

Con opciones:
```bash
python backend/run.py --host 0.0.0.0 --port 8000 --log-level debug
```

### Opción 2: Uvicorn directo

```bash
# Desde el directorio backend/
cd backend
uvicorn server:app --host 0.0.0.0 --port 8000
```

### Opción 3: Python directo

```bash
# Desde el directorio backend/
cd backend
python server.py
```

## Verificar que funciona

### 1. Health Check

```bash
curl http://localhost:8000/health
```

Respuesta esperada:
```json
{
  "status": "healthy",
  "pipeline_active": true,
  "current_stage": "idle",
  "connected_clients": 0
}
```

### 2. Conectar frontend

1. Arrancar el frontend (desde `frontend/frontend-app/`):
   ```bash
   npm run dev
   ```

2. Abrir navegador en `http://localhost:5173`

3. Debería ver "Connected" en la interfaz

4. Decir "Hey Jarvis" y luego un comando

5. El sistema debería:
   - Detectar wake word
   - Transcribir tu comando
   - Responder "Escuché: [tu comando]"
   - Volver a estado idle

## Configuración

### Cambiar modelo de Whisper

Editar `audio_pipeline.py`:
```python
audio_pipeline = AudioPipeline(
    whisper_model="small",  # tiny, base, small, medium, large
    event_callback=pipeline_event_callback
)
```

Modelos más pequeños = más rápido, menos preciso
Modelos más grandes = más lento, más preciso

**Recomendado**: `base` (balance entre velocidad y precisión)

### Cambiar threshold de wake word

Editar `audio_pipeline.py`, línea ~46:
```python
self.oww_detector = OpenWakeWordDetector(
    models=["hey_jarvis_v0.1"],
    threshold=0.5,  # 0.0 = muy sensible, 1.0 = poco sensible
    auto_download=True
)
```

**Recomendado**: `0.3-0.5` para ambientes silenciosos, `0.6-0.8` para ambientes ruidosos

### Cambiar silencio threshold

Editar `audio_pipeline.py`, línea ~62:
```python
self.silence_threshold = 5.0  # segundos de silencio antes de finalizar
```

## Troubleshooting

### Error: "Piper TTS no está instalado"

```bash
pip install piper-tts
python download_piper_voices.py
```

### Error: "openWakeWord no disponible"

```bash
pip install openwakeword>=0.5.1
```

### Error: "No se detecta el micrófono"

Verifica que tienes un micrófono conectado y con permisos:
```bash
python -c "import sounddevice as sd; print(sd.query_devices())"
```

### Frontend no se conecta

1. Verifica que el servidor está corriendo:
   ```bash
   curl http://localhost:8000/health
   ```

2. Verifica que el frontend apunta a la URL correcta (`ws://localhost:8000/pipeline`)

3. Verifica CORS en `server.py` (debería permitir `localhost:5173`)

### Wake word no se detecta

1. Aumenta el volumen del micrófono
2. Reduce el threshold (línea ~46 en `audio_pipeline.py`)
3. Di "Hey Jarvis" más claramente
4. Verifica que no hay ruido de fondo excesivo

### TTS no se escucha

1. Verifica que tienes voces descargadas:
   ```bash
   ls piper_voices/
   ```

2. Verifica que el volumen del sistema está activado

3. Prueba TTS standalone:
   ```bash
   python speak_piper.py
   ```

## Desarrollo

### Estructura de archivos

```
backend/
├── __init__.py           # Marca el directorio como paquete Python
├── server.py             # Servidor FastAPI con WebSocket
├── audio_pipeline.py     # Pipeline de audio (Wake Word → STT → TTS)
├── run.py               # Script de inicio
├── requirements.txt     # Dependencias
└── README.md           # Esta documentación
```

### Añadir nuevo evento

1. Emitir en `audio_pipeline.py`:
   ```python
   self._emit_event("mi_evento", {
       "mi_dato": "valor"
   })
   ```

2. El servidor automáticamente lo broadcaste a todos los clientes

3. El frontend lo recibe en `useWebSocket.ts`:
   ```typescript
   case 'mi_evento':
       // Manejar evento
       break;
   ```

### Testing

Probar pipeline standalone (sin servidor):
```bash
cd backend
python audio_pipeline.py
```

Debería imprimir eventos en consola cuando detecta wake word y transcribe.

## Próximos Pasos

Cuando tu compañero integre el LLM:

1. Modificar `audio_pipeline.py`, método `finalize_command()`:
   ```python
   # Reemplazar esto:
   response_text = f"Escuché: {complete_command}"

   # Con esto:
   from ollama_client import OllamaClient
   llm = OllamaClient()
   response_text = llm.generate(complete_command)
   ```

2. Añadir evento `llm_processing`:
   ```python
   self._emit_event("llm_processing", {
       "prompt": complete_command
   })
   ```

3. El resto del código ya está listo para integrarse.

## Licencia

Proyecto interno - Smart Voice Assistant
