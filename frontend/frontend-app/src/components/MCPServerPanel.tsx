import { motion } from 'framer-motion';
import { Server, CheckCircle2, XCircle, AlertCircle, Zap } from 'lucide-react';
import { useAppStore } from '../store';
import type { MCPServer } from '../types';

interface ServerCardProps {
  server: MCPServer;
}

const ServerCard = ({ server }: ServerCardProps) => {
  const { currentMCPCall, mcpCallHistory } = useAppStore();

  const statusIcon = {
    connected: <CheckCircle2 className="w-4 h-4 text-success" />,
    disconnected: <XCircle className="w-4 h-4 text-text-secondary" />,
    error: <AlertCircle className="w-4 h-4 text-error" />,
  }[server.status];

  const statusColor = {
    connected: 'border-success',
    disconnected: 'border-dark-border',
    error: 'border-error',
  }[server.status];

  // Get recent calls for this server
  const recentCalls = mcpCallHistory
    .filter((call) => call.server === server.name)
    .slice(-3)
    .reverse();

  const isExecuting =
    currentMCPCall?.server === server.name && !currentMCPCall?.endTime;

  return (
    <motion.div
      className={`glass-card p-4 border-l-4 ${statusColor} relative`}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ scale: 1.01 }}
    >
      {/* Executing indicator */}
      {isExecuting && (
        <motion.div
          className="absolute top-2 right-2"
          animate={{ rotate: 360 }}
          transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
        >
          <Zap className="w-5 h-5 text-accent-cyan" />
        </motion.div>
      )}

      {/* Server header */}
      <div className="flex items-center gap-2 mb-3">
        <Server className="w-5 h-5 text-accent-blue" />
        <h3 className="text-base font-semibold text-text-primary capitalize">
          {server.name.replace('_', ' ')}
        </h3>
        {statusIcon}
      </div>

      {/* Tools list */}
      <div className="mb-3">
        <div className="text-xs text-text-secondary mb-1">Tools:</div>
        {server.tools.length > 0 ? (
          <div className="space-y-1">
            {server.tools.slice(0, 3).map((tool) => (
              <div
                key={tool.name}
                className="text-xs font-mono text-accent-cyan bg-dark-bg px-2 py-1 rounded"
              >
                {tool.name}
              </div>
            ))}
            {server.tools.length > 3 && (
              <div className="text-xs text-text-secondary">
                +{server.tools.length - 3} more
              </div>
            )}
          </div>
        ) : (
          <div className="text-xs text-text-secondary italic">No tools available</div>
        )}
      </div>

      {/* Recent calls */}
      {recentCalls.length > 0 && (
        <div className="border-t border-dark-border pt-3 mt-3">
          <div className="text-xs text-text-secondary mb-2">Recent calls:</div>
          <div className="space-y-1">
            {recentCalls.map((call, idx) => (
              <motion.div
                key={`${call.toolName}-${call.startTime}`}
                className={`text-xs px-2 py-1 rounded flex items-center justify-between ${
                  call.result?.success
                    ? 'bg-success bg-opacity-10 text-success'
                    : 'bg-error bg-opacity-10 text-error'
                }`}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: idx * 0.1 }}
              >
                <span className="font-mono truncate">{call.toolName}</span>
                {call.duration && (
                  <span className="text-text-secondary ml-2">
                    {call.duration.toFixed(0)}ms
                  </span>
                )}
              </motion.div>
            ))}
          </div>
        </div>
      )}

      {/* Current execution */}
      {isExecuting && currentMCPCall && (
        <motion.div
          className="mt-3 p-2 bg-accent-cyan bg-opacity-10 rounded border border-accent-cyan"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
        >
          <div className="text-xs text-accent-cyan font-semibold mb-1">
            Executing: {currentMCPCall.toolName}
          </div>
          <div className="text-xs text-text-secondary font-mono">
            {JSON.stringify(currentMCPCall.arguments, null, 2)
              .split('\n')
              .slice(0, 3)
              .join('\n')}
          </div>
        </motion.div>
      )}
    </motion.div>
  );
};

export const MCPServerPanel = () => {
  const mcpServers = useAppStore((state) => state.mcpServers);

  return (
    <div className="glass-card p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-bold text-gradient">MCP Servers</h2>
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-success animate-pulse" />
          <span className="text-xs text-text-secondary">
            {mcpServers.filter((s) => s.status === 'connected').length}/
            {mcpServers.length} connected
          </span>
        </div>
      </div>

      <div className="space-y-4">
        {mcpServers.length > 0 ? (
          mcpServers.map((server) => (
            <ServerCard key={server.name} server={server} />
          ))
        ) : (
          <div className="text-center py-8 text-text-secondary">
            <Server className="w-12 h-12 mx-auto mb-3 opacity-50" />
            <p className="text-sm">No MCP servers configured</p>
          </div>
        )}
      </div>
    </div>
  );
};
