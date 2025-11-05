import { useEffect } from 'react';
import { motion } from 'framer-motion';
import { Wifi, WifiOff } from 'lucide-react';
import { useAppStore } from './store';
import { useWebSocket } from './hooks/useWebSocket';
import { PipelineVisualizer } from './components/PipelineVisualizer';
import { TranscriptionDisplay } from './components/TranscriptionDisplay';
import { DeviceGrid } from './components/DeviceGrid';
import { MCPServerPanel } from './components/MCPServerPanel';
import { MetricsPanel } from './components/MetricsPanel';

function App() {
  const wsConnected = useAppStore((state) => state.wsConnected);
  const { initializeRooms, initializeMCPServers } = useAppStore();

  // Initialize WebSocket
  useWebSocket();

  // Initialize data on mount
  useEffect(() => {
    initializeRooms();
    initializeMCPServers();
  }, [initializeRooms, initializeMCPServers]);

  return (
    <div className="min-h-screen bg-dark-bg text-text-primary p-6">
      {/* Header */}
      <header className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-4xl font-bold text-gradient mb-2">
              Smart Voice Assistant
            </h1>
            <p className="text-text-secondary text-sm">
              AI-powered voice control with real-time visualization
            </p>
          </div>

          {/* Connection status */}
          <motion.div
            className={`flex items-center gap-2 px-4 py-2 rounded-full ${
              wsConnected
                ? 'bg-success bg-opacity-10'
                : 'bg-error bg-opacity-10'
            }`}
            animate={{
              opacity: wsConnected ? 1 : [1, 0.5, 1],
            }}
            transition={{
              duration: 1.5,
              repeat: wsConnected ? 0 : Infinity,
            }}
          >
            {wsConnected ? (
              <>
                <Wifi className="w-4 h-4 text-success" />
                <span className="text-sm text-success font-medium">
                  Connected
                </span>
              </>
            ) : (
              <>
                <WifiOff className="w-4 h-4 text-error" />
                <span className="text-sm text-error font-medium">
                  Disconnected
                </span>
              </>
            )}
          </motion.div>
        </div>
      </header>

      {/* Main content */}
      <div className="grid grid-cols-12 gap-6">
        {/* Pipeline visualizer - Full width */}
        <div className="col-span-12">
          <PipelineVisualizer />
        </div>

        {/* Left column: Transcription + MCP Servers */}
        <div className="col-span-12 lg:col-span-4 space-y-6">
          <div className="h-[400px]">
            <TranscriptionDisplay />
          </div>
          <MCPServerPanel />
        </div>

        {/* Middle column: Smart Room */}
        <div className="col-span-12 lg:col-span-5">
          <DeviceGrid />
        </div>

        {/* Right column: Metrics */}
        <div className="col-span-12 lg:col-span-3">
          <MetricsPanel />
        </div>
      </div>

      {/* Footer */}
      <footer className="mt-8 text-center text-text-secondary text-sm">
        <p>
          Built with React + Vite + Tailwind CSS · Powered by OpenAI Whisper,
          Claude, and MCP
        </p>
      </footer>
    </div>
  );
}

export default App;
