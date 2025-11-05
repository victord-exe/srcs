import { useEffect, useRef, useCallback } from 'react';
import { useAppStore } from '../store';
import type { PipelineEvent, MCPToolCall } from '../types';

const WS_URL = 'ws://localhost:8000/pipeline';
const RECONNECT_DELAY = 3000;

export const useWebSocket = () => {
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout>();

  const {
    setCurrentStage,
    setTranscription,
    clearTranscription,
    setLLMResponse,
    setCurrentMCPCall,
    addMCPCallToHistory,
    updateDeviceState,
    setWakeWordConfidence,
    setWSConnected,
    addCommand,
    updateMetrics,
  } = useAppStore();

  const handleMessage = useCallback((event: MessageEvent) => {
    try {
      const pipelineEvent: PipelineEvent = JSON.parse(event.data);
      const { stage, data, timestamp } = pipelineEvent;

      console.log('Pipeline event:', stage, data);

      switch (stage) {
        case 'wake_word':
          setCurrentStage('wake_word');
          setWakeWordConfidence(data.confidence || 0);
          setTimeout(() => setCurrentStage('listening'), 500);
          break;

        case 'listening':
          setCurrentStage('listening');
          clearTranscription();
          break;

        case 'transcribing':
          setCurrentStage('transcribing');
          setTranscription(data.text, data.is_final || false);
          break;

        case 'llm_processing':
          setCurrentStage('llm_processing');
          if (data.response) {
            setLLMResponse(data.response);
          }
          break;

        case 'mcp_executing':
          setCurrentStage('mcp_executing');
          const toolCall: MCPToolCall = data;

          if (toolCall.endTime) {
            // Tool execution completed
            toolCall.duration = toolCall.endTime - toolCall.startTime;
            addMCPCallToHistory(toolCall);
            setCurrentMCPCall(null);

            // Update device state if it's a light control command
            if (toolCall.toolName === 'turn_on_light' && toolCall.result?.success) {
              const room = toolCall.arguments.room;
              const brightness = toolCall.arguments.brightness || 100;
              updateDeviceState(room, `light_${room}`, {
                power: true,
                brightness: brightness,
              });
            } else if (toolCall.toolName === 'turn_off_light' && toolCall.result?.success) {
              const room = toolCall.arguments.room;
              updateDeviceState(room, `light_${room}`, {
                power: false,
                brightness: 0,
              });
            }
          } else {
            // Tool execution started
            setCurrentMCPCall(toolCall);
          }
          break;

        case 'tts_speaking':
          setCurrentStage('tts_speaking');
          break;

        case 'complete':
          setCurrentStage('complete');

          // Add to command history
          if (data.command) {
            addCommand({
              id: `cmd_${Date.now()}`,
              timestamp: timestamp,
              text: data.command.text,
              response: data.command.response,
              success: data.command.success,
              duration: data.command.duration,
              mcpCalls: data.command.mcpCalls,
            });
          }

          // Update metrics
          if (data.metrics) {
            updateMetrics(data.metrics);
          }

          // Return to idle after a short delay
          setTimeout(() => {
            setCurrentStage('idle');
            clearTranscription();
          }, 2000);
          break;

        case 'idle':
          setCurrentStage('idle');
          break;

        default:
          console.warn('Unknown pipeline stage:', stage);
      }
    } catch (error) {
      console.error('Error parsing WebSocket message:', error);
    }
  }, [
    setCurrentStage,
    setTranscription,
    clearTranscription,
    setLLMResponse,
    setCurrentMCPCall,
    addMCPCallToHistory,
    updateDeviceState,
    setWakeWordConfidence,
    addCommand,
    updateMetrics,
  ]);

  const connect = useCallback(() => {
    try {
      wsRef.current = new WebSocket(WS_URL);

      wsRef.current.onopen = () => {
        console.log('WebSocket connected');
        setWSConnected(true);
        if (reconnectTimeoutRef.current) {
          clearTimeout(reconnectTimeoutRef.current);
        }
      };

      wsRef.current.onmessage = handleMessage;

      wsRef.current.onerror = (error) => {
        console.error('WebSocket error:', error);
      };

      wsRef.current.onclose = () => {
        console.log('WebSocket disconnected');
        setWSConnected(false);

        // Attempt to reconnect
        reconnectTimeoutRef.current = setTimeout(() => {
          console.log('Attempting to reconnect...');
          connect();
        }, RECONNECT_DELAY);
      };
    } catch (error) {
      console.error('Error creating WebSocket:', error);
      setWSConnected(false);
    }
  }, [handleMessage, setWSConnected]);

  useEffect(() => {
    connect();

    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [connect]);

  return {
    sendMessage: (message: any) => {
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify(message));
      }
    },
  };
};
