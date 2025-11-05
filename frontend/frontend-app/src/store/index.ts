import { create } from 'zustand';
import type {
  PipelineStage,
  MCPToolCall,
  Room,
  MCPServer,
  Metrics,
  Command,
} from '../types';

interface AppState {
  // Pipeline state
  currentStage: PipelineStage;
  setCurrentStage: (stage: PipelineStage) => void;

  // Transcription
  transcriptionText: string;
  transcriptionFinal: boolean;
  setTranscription: (text: string, isFinal: boolean) => void;
  clearTranscription: () => void;

  // LLM Response
  llmResponse: string;
  setLLMResponse: (response: string) => void;

  // MCP Tool Calls
  currentMCPCall: MCPToolCall | null;
  mcpCallHistory: MCPToolCall[];
  setCurrentMCPCall: (call: MCPToolCall | null) => void;
  addMCPCallToHistory: (call: MCPToolCall) => void;

  // Smart Room Devices
  rooms: Room[];
  updateDeviceState: (roomId: string, deviceId: string, state: any) => void;
  initializeRooms: () => void;

  // MCP Servers
  mcpServers: MCPServer[];
  updateMCPServer: (server: MCPServer) => void;
  initializeMCPServers: () => void;

  // Metrics
  metrics: Metrics;
  updateMetrics: (metrics: Partial<Metrics>) => void;

  // Command History
  commandHistory: Command[];
  addCommand: (command: Command) => void;

  // Wake word confidence
  wakeWordConfidence: number;
  setWakeWordConfidence: (confidence: number) => void;

  // WebSocket connection status
  wsConnected: boolean;
  setWSConnected: (connected: boolean) => void;
}

export const useAppStore = create<AppState>((set) => ({
  // Pipeline state
  currentStage: 'idle',
  setCurrentStage: (stage) => set({ currentStage: stage }),

  // Transcription
  transcriptionText: '',
  transcriptionFinal: false,
  setTranscription: (text, isFinal) =>
    set({ transcriptionText: text, transcriptionFinal: isFinal }),
  clearTranscription: () =>
    set({ transcriptionText: '', transcriptionFinal: false }),

  // LLM Response
  llmResponse: '',
  setLLMResponse: (response) => set({ llmResponse: response }),

  // MCP Tool Calls
  currentMCPCall: null,
  mcpCallHistory: [],
  setCurrentMCPCall: (call) => set({ currentMCPCall: call }),
  addMCPCallToHistory: (call) =>
    set((state) => ({
      mcpCallHistory: [...state.mcpCallHistory, call].slice(-20), // Keep last 20
    })),

  // Smart Room Devices
  rooms: [],
  updateDeviceState: (roomId, deviceId, newState) =>
    set((state) => ({
      rooms: state.rooms.map((room) =>
        room.id === roomId
          ? {
              ...room,
              devices: room.devices.map((device) =>
                device.id === deviceId
                  ? { ...device, state: { ...device.state, ...newState } }
                  : device
              ),
            }
          : room
      ),
    })),
  initializeRooms: () =>
    set({
      rooms: [
        {
          id: 'living_room',
          name: 'living_room',
          displayName: 'Sala',
          devices: [
            {
              id: 'light_living',
              room: 'living_room',
              type: 'light',
              state: { power: false, brightness: 0 },
            },
            {
              id: 'sensor_living',
              room: 'living_room',
              type: 'sensor',
              state: { temperature: 22.5, humidity: 45, motion: false },
            },
          ],
        },
        {
          id: 'bedroom',
          name: 'bedroom',
          displayName: 'Dormitorio',
          devices: [
            {
              id: 'light_bedroom',
              room: 'bedroom',
              type: 'light',
              state: { power: false, brightness: 0 },
            },
            {
              id: 'sensor_bedroom',
              room: 'bedroom',
              type: 'sensor',
              state: { temperature: 21.0, humidity: 50, motion: false },
            },
          ],
        },
        {
          id: 'kitchen',
          name: 'kitchen',
          displayName: 'Cocina',
          devices: [
            {
              id: 'light_kitchen',
              room: 'kitchen',
              type: 'light',
              state: { power: false, brightness: 0 },
            },
            {
              id: 'sensor_kitchen',
              room: 'kitchen',
              type: 'sensor',
              state: { temperature: 20.0, humidity: 55, motion: false },
            },
          ],
        },
        {
          id: 'bathroom',
          name: 'bathroom',
          displayName: 'Baño',
          devices: [
            {
              id: 'light_bathroom',
              room: 'bathroom',
              type: 'light',
              state: { power: false, brightness: 0 },
            },
            {
              id: 'sensor_bathroom',
              room: 'bathroom',
              type: 'sensor',
              state: { temperature: 23.0, humidity: 60, motion: false },
            },
          ],
        },
      ],
    }),

  // MCP Servers
  mcpServers: [],
  updateMCPServer: (server) =>
    set((state) => ({
      mcpServers: state.mcpServers.some((s) => s.name === server.name)
        ? state.mcpServers.map((s) => (s.name === server.name ? server : s))
        : [...state.mcpServers, server],
    })),
  initializeMCPServers: () =>
    set({
      mcpServers: [
        {
          name: 'smart_home',
          status: 'disconnected',
          tools: [],
        },
      ],
    }),

  // Metrics
  metrics: {
    totalCommands: 0,
    successRate: 0,
    averageLatency: 0,
    stageLatencies: {
      wakeWord: 0,
      stt: 0,
      llm: 0,
      mcp: 0,
      tts: 0,
    },
  },
  updateMetrics: (newMetrics) =>
    set((state) => ({
      metrics: { ...state.metrics, ...newMetrics },
    })),

  // Command History
  commandHistory: [],
  addCommand: (command) =>
    set((state) => ({
      commandHistory: [...state.commandHistory, command].slice(-50), // Keep last 50
      metrics: {
        ...state.metrics,
        totalCommands: state.metrics.totalCommands + 1,
      },
    })),

  // Wake word confidence
  wakeWordConfidence: 0,
  setWakeWordConfidence: (confidence) => set({ wakeWordConfidence: confidence }),

  // WebSocket connection status
  wsConnected: false,
  setWSConnected: (connected) => set({ wsConnected: connected }),
}));
