import { motion, AnimatePresence } from 'framer-motion';
import { Lightbulb, Thermometer, Activity } from 'lucide-react';
import { useAppStore } from '../store';
import type { Room } from '../types';

interface RoomCardProps {
  room: Room;
}

const RoomCard = ({ room }: RoomCardProps) => {
  const light = room.devices.find((d) => d.type === 'light');
  const sensor = room.devices.find((d) => d.type === 'sensor');

  const isLightOn = light?.state.power || false;
  const brightness = light?.state.brightness || 0;
  const temperature = sensor?.state.temperature || 0;
  const hasMotion = sensor?.state.motion || false;

  return (
    <motion.div
      className="glass-card p-4 relative overflow-hidden"
      whileHover={{ scale: 1.02 }}
      transition={{ duration: 0.2 }}
    >
      {/* Background glow when light is on */}
      <AnimatePresence>
        {isLightOn && (
          <motion.div
            className="absolute inset-0 bg-gradient-to-br from-yellow-500/20 to-orange-500/10"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          />
        )}
      </AnimatePresence>

      <div className="relative z-10">
        {/* Room name */}
        <h3 className="text-lg font-semibold mb-4 text-text-primary">
          {room.displayName}
        </h3>

        {/* Light control */}
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <motion.div
              animate={{
                color: isLightOn ? '#fbbf24' : '#6b7280',
                filter: isLightOn
                  ? 'drop-shadow(0 0 8px rgba(251, 191, 36, 0.6))'
                  : 'none',
              }}
              transition={{ duration: 0.3 }}
            >
              <Lightbulb
                className={`w-6 h-6 ${isLightOn ? 'fill-current' : ''}`}
              />
            </motion.div>
            <span className="text-sm text-text-secondary">Light</span>
          </div>

          <div className="text-right">
            <div
              className={`text-sm font-medium ${
                isLightOn ? 'text-success' : 'text-text-secondary'
              }`}
            >
              {isLightOn ? 'ON' : 'OFF'}
            </div>
            {isLightOn && (
              <div className="text-xs text-text-secondary">{brightness}%</div>
            )}
          </div>
        </div>

        {/* Brightness bar */}
        {isLightOn && (
          <motion.div
            className="w-full h-1.5 bg-dark-border rounded-full overflow-hidden mb-4"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
          >
            <motion.div
              className="h-full bg-gradient-to-r from-yellow-500 to-orange-500"
              initial={{ width: 0 }}
              animate={{ width: `${brightness}%` }}
              transition={{ duration: 0.5 }}
            />
          </motion.div>
        )}

        {/* Temperature */}
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center gap-2">
            <Thermometer className="w-5 h-5 text-accent-cyan" />
            <span className="text-sm text-text-secondary">Temperature</span>
          </div>
          <span className="text-sm font-medium text-text-primary">
            {temperature.toFixed(1)}°C
          </span>
        </div>

        {/* Motion sensor */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Activity
              className={`w-5 h-5 ${
                hasMotion ? 'text-success' : 'text-text-secondary'
              }`}
            />
            <span className="text-sm text-text-secondary">Motion</span>
          </div>
          <motion.div
            className={`w-2 h-2 rounded-full ${
              hasMotion ? 'bg-success' : 'bg-text-secondary'
            }`}
            animate={{
              scale: hasMotion ? [1, 1.5, 1] : 1,
            }}
            transition={{
              duration: 1,
              repeat: hasMotion ? Infinity : 0,
            }}
          />
        </div>
      </div>
    </motion.div>
  );
};

export const DeviceGrid = () => {
  const rooms = useAppStore((state) => state.rooms);

  return (
    <div className="glass-card p-6">
      <h2 className="text-xl font-bold mb-6 text-gradient">Smart Room</h2>

      <div className="grid grid-cols-2 gap-4">
        {rooms.map((room) => (
          <RoomCard key={room.id} room={room} />
        ))}
      </div>

      {/* Legend */}
      <div className="mt-6 pt-4 border-t border-dark-border">
        <div className="flex items-center justify-center gap-6 text-xs text-text-secondary">
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded-full bg-success" />
            <span>Active</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded-full bg-text-secondary" />
            <span>Inactive</span>
          </div>
        </div>
      </div>
    </div>
  );
};
