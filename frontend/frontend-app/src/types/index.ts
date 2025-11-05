// Pipeline stages
export type PipelineStage =
  | 'idle'
  | 'wake_word'
  | 'listening'
  | 'transcribing'
  | 'llm_processing'
  | 'mcp_executing'
  | 'tts_speaking'
  | 'complete';

// WebSocket message types
export interface PipelineEvent {
  stage: PipelineStage;
  timestamp: number;
  data: any;
}

export interface WakeWordEvent {
  detected: boolean;
  confidence: number;
}

export interface STTEvent {
  text: string;
  is_final: boolean;
}

export interface LLMEvent {
  status: 'processing' | 'complete';
  response?: string;
}

export interface MCPToolCall {
  toolName: string;
  server: string;
  arguments: Record<string, any>;
  result?: {
    success: boolean;
    content: string;
    error?: string;
  };
  startTime: number;
  endTime?: number;
  duration?: number;
}

export interface TTSEvent {
  text: string;
  status: 'generating' | 'playing' | 'complete';
}

// Device types for smart room
export interface Device {
  id: string;
  room: string;
  type: 'light' | 'thermostat' | 'sensor';
  state: {
    power?: boolean;
    brightness?: number;
    temperature?: number;
    humidity?: number;
    motion?: boolean;
  };
}

export interface Room {
  id: string;
  name: string;
  displayName: string;
  devices: Device[];
}

// MCP Server types
export interface MCPTool {
  name: string;
  description: string;
  inputSchema: any;
}

export interface MCPServer {
  name: string;
  status: 'connected' | 'disconnected' | 'error';
  tools: MCPTool[];
  lastActivity?: number;
}

// Metrics types
export interface Metrics {
  totalCommands: number;
  successRate: number;
  averageLatency: number;
  stageLatencies: {
    wakeWord: number;
    stt: number;
    llm: number;
    mcp: number;
    tts: number;
  };
}

// Command history
export interface Command {
  id: string;
  timestamp: number;
  text: string;
  response: string;
  success: boolean;
  duration: number;
  mcpCalls?: MCPToolCall[];
}
