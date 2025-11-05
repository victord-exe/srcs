# Smart Voice Assistant Frontend

Interfaz web futurista para visualizar en tiempo real el pipeline completo de un asistente de voz inteligente.

## Características

### 🎨 Diseño Futurista
- Tema oscuro con efectos de glass morphism
- Gradientes cyan/purple/blue
- Animaciones suaves con Framer Motion
- Efectos de glow y pulse en elementos activos

### 📊 Componentes Principales

#### 1. Pipeline Visualizer
Muestra el flujo completo del pipeline con animaciones en tiempo real:
- Wake Word Detection
- Listening
- Whisper STT
- LLM Agent
- MCP Tools
- TTS

#### 2. Smart Room Grid
Visualización de 4 habitaciones (Sala, Dormitorio, Cocina, Baño):
- Estado de luces (ON/OFF con brillo)
- Temperatura ambiente
- Sensor de movimiento
- Actualización en tiempo real vía WebSocket

#### 3. MCP Server Panel
Monitoreo de servidores MCP:
- Estado de conexión
- Tools disponibles
- Logs de ejecución
- Llamadas recientes

#### 4. Transcription Display
Conversación en tiempo real:
- Transcripción parcial y final
- Respuestas del asistente
- Historial de comandos
- Indicadores de actividad

#### 5. Metrics Panel
Métricas del sistema:
- Total de comandos
- Tasa de éxito
- Latencia promedio
- Latencia por etapa

## Stack Tecnológico

- **React 18** con TypeScript
- **Vite** - Build tool ultrarrápido
- **Tailwind CSS** - Utility-first CSS
- **Framer Motion** - Animaciones
- **Zustand** - State management
- **Lucide React** - Iconos
- **Recharts** - Gráficos (preparado para uso futuro)

## Instalación

```bash
# Instalar dependencias
npm install

# Modo desarrollo
npm run dev

# Build para producción
npm run build

# Preview del build
npm run preview
```

## Desarrollo

El frontend se conecta a un servidor WebSocket en `ws://localhost:8000/pipeline` para recibir eventos en tiempo real.

### Estructura de Eventos WebSocket

```typescript
interface PipelineEvent {
  stage: 'wake_word' | 'listening' | 'transcribing' | 'llm_processing' | 'mcp_executing' | 'tts_speaking' | 'complete';
  timestamp: number;
  data: any;
}
```

### Ejemplo de evento:

```json
{
  "stage": "mcp_executing",
  "timestamp": 1699123456789,
  "data": {
    "toolName": "turn_on_light",
    "server": "smart_home",
    "arguments": {
      "room": "living_room",
      "brightness": 80
    },
    "result": {
      "success": true,
      "content": "Light turned on successfully"
    },
    "startTime": 1699123456000,
    "endTime": 1699123456789
  }
}
```

## Docker

```bash
# Build image
docker build -t smart-voice-frontend .

# Run container
docker run -p 3000:80 smart-voice-frontend
```

## Configuración

### WebSocket URL
Editar en `src/hooks/useWebSocket.ts`:
```typescript
const WS_URL = 'ws://localhost:8000/pipeline';
```

### Colores del tema
Editar en `tailwind.config.js`:
```javascript
colors: {
  'dark-bg': '#0a0e27',
  'dark-card': '#1a1f3a',
  'accent-cyan': '#00d9ff',
  'accent-purple': '#b44aff',
  // ...
}
```

## Estado Global (Zustand)

El estado de la aplicación se maneja con Zustand en `src/store/index.ts`:

- `currentStage` - Etapa actual del pipeline
- `transcriptionText` - Texto transcrito
- `rooms` - Estado de las habitaciones
- `mcpServers` - Servidores MCP disponibles
- `metrics` - Métricas del sistema
- `commandHistory` - Historial de comandos

## Integración con Backend

El frontend está diseñado para trabajar con:

1. **Backend WebSocket** (FastAPI): Recibe eventos del pipeline
2. **STT Voice Interface**: OpenWakeWord + Whisper
3. **LLM Agent**: Claude/Ollama con tools MCP
4. **MCP Servers**: Smart Home, Calendar, etc.

## Demo

Para demostrar el sistema completo:

1. Inicia el backend WebSocket
2. Inicia el frontend: `npm run dev`
3. Di "Hey Jarvis"
4. Observa el pipeline en acción
5. Comandos de ejemplo:
   - "Enciende las luces de la sala al 80%"
   - "Apaga las luces del dormitorio"
   - "¿Cuál es la temperatura de la cocina?"

## Estructura del Proyecto

```
frontend-app/
├── src/
│   ├── components/       # Componentes React
│   │   ├── PipelineVisualizer.tsx
│   │   ├── DeviceGrid.tsx
│   │   ├── MCPServerPanel.tsx
│   │   ├── MetricsPanel.tsx
│   │   └── TranscriptionDisplay.tsx
│   ├── hooks/            # Custom hooks
│   │   └── useWebSocket.ts
│   ├── store/            # Zustand store
│   │   └── index.ts
│   ├── types/            # TypeScript types
│   │   └── index.ts
│   ├── styles/           # CSS global
│   │   └── index.css
│   ├── App.tsx           # Componente principal
│   └── main.tsx          # Entry point
├── public/               # Assets estáticos
├── Dockerfile            # Multi-stage build
├── nginx.conf            # Configuración Nginx
├── package.json
├── vite.config.ts
├── tailwind.config.js
└── tsconfig.json
```

## Contribuir

1. Fork el proyecto
2. Crea tu feature branch
3. Commit tus cambios
4. Push al branch
5. Abre un Pull Request

## Licencia

MIT
