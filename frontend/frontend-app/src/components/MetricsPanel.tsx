import { motion } from 'framer-motion';
import { Activity, TrendingUp, Clock, CheckCircle2 } from 'lucide-react';
import { useAppStore } from '../store';

interface MetricCardProps {
  label: string;
  value: string | number;
  unit?: string;
  icon: React.ReactNode;
  color: string;
}

const MetricCard = ({ label, value, unit, icon, color }: MetricCardProps) => {
  return (
    <motion.div
      className="glass-card p-4"
      whileHover={{ scale: 1.02 }}
      transition={{ duration: 0.2 }}
    >
      <div className="flex items-center justify-between mb-2">
        <span className="text-xs text-text-secondary">{label}</span>
        <div className={`text-${color}`}>{icon}</div>
      </div>
      <div className="flex items-baseline gap-1">
        <span className="text-2xl font-bold text-text-primary">{value}</span>
        {unit && <span className="text-sm text-text-secondary">{unit}</span>}
      </div>
    </motion.div>
  );
};

export const MetricsPanel = () => {
  const metrics = useAppStore((state) => state.metrics);
  const commandHistory = useAppStore((state) => state.commandHistory);

  const successfulCommands = commandHistory.filter((cmd) => cmd.success).length;
  const successRate =
    commandHistory.length > 0
      ? Math.round((successfulCommands / commandHistory.length) * 100)
      : 0;

  return (
    <div className="glass-card p-6">
      <h2 className="text-xl font-bold mb-6 text-gradient">Metrics</h2>

      {/* Main metrics grid */}
      <div className="grid grid-cols-2 gap-4 mb-6">
        <MetricCard
          label="Total Commands"
          value={metrics.totalCommands}
          icon={<Activity className="w-5 h-5" />}
          color="accent-cyan"
        />
        <MetricCard
          label="Success Rate"
          value={successRate}
          unit="%"
          icon={<CheckCircle2 className="w-5 h-5" />}
          color="success"
        />
        <MetricCard
          label="Avg Latency"
          value={metrics.averageLatency.toFixed(1)}
          unit="s"
          icon={<Clock className="w-5 h-5" />}
          color="accent-purple"
        />
        <MetricCard
          label="Pipeline Efficiency"
          value={metrics.averageLatency > 0 ? Math.min(100, Math.round(5000 / metrics.averageLatency)) : 0}
          unit="%"
          icon={<TrendingUp className="w-5 h-5" />}
          color="accent-blue"
        />
      </div>

      {/* Stage latencies */}
      <div className="border-t border-dark-border pt-4">
        <h3 className="text-sm font-semibold mb-3 text-text-primary">
          Stage Latencies
        </h3>
        <div className="space-y-2">
          {Object.entries(metrics.stageLatencies).map(([stage, latency]) => {
            const maxLatency = 3000; // 3s max for visual scaling
            const percentage = Math.min(100, (latency / maxLatency) * 100);

            return (
              <div key={stage} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-text-secondary capitalize">
                    {stage.replace(/([A-Z])/g, ' $1').trim()}
                  </span>
                  <span className="text-text-primary font-mono">
                    {latency.toFixed(0)}ms
                  </span>
                </div>
                <div className="w-full h-2 bg-dark-border rounded-full overflow-hidden">
                  <motion.div
                    className="h-full bg-gradient-to-r from-accent-cyan to-accent-purple"
                    initial={{ width: 0 }}
                    animate={{ width: `${percentage}%` }}
                    transition={{ duration: 0.5 }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Recent activity indicator */}
      {commandHistory.length > 0 && (
        <div className="mt-6 pt-4 border-t border-dark-border">
          <div className="flex items-center justify-between">
            <span className="text-xs text-text-secondary">Last activity</span>
            <span className="text-xs text-text-primary">
              {new Date(
                commandHistory[commandHistory.length - 1].timestamp
              ).toLocaleTimeString()}
            </span>
          </div>
        </div>
      )}
    </div>
  );
};
