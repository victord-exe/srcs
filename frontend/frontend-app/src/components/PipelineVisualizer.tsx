import { motion } from 'framer-motion';
import { Mic, Ear, MessageSquare, Brain, Zap, Volume2 } from 'lucide-react';
import { useAppStore } from '../store';
import type { PipelineStage } from '../types';

interface PipelineNode {
  id: PipelineStage;
  label: string;
  icon: React.ReactNode;
  color: string;
}

const pipelineNodes: PipelineNode[] = [
  {
    id: 'wake_word',
    label: 'Wake Word',
    icon: <Ear className="w-6 h-6" />,
    color: 'accent-cyan',
  },
  {
    id: 'listening',
    label: 'Listening',
    icon: <Mic className="w-6 h-6" />,
    color: 'accent-cyan',
  },
  {
    id: 'transcribing',
    label: 'Whisper STT',
    icon: <MessageSquare className="w-6 h-6" />,
    color: 'accent-blue',
  },
  {
    id: 'llm_processing',
    label: 'LLM Agent',
    icon: <Brain className="w-6 h-6" />,
    color: 'accent-purple',
  },
  {
    id: 'mcp_executing',
    label: 'MCP Tools',
    icon: <Zap className="w-6 h-6" />,
    color: 'success',
  },
  {
    id: 'tts_speaking',
    label: 'TTS',
    icon: <Volume2 className="w-6 h-6" />,
    color: 'accent-blue',
  },
];

export const PipelineVisualizer = () => {
  const currentStage = useAppStore((state) => state.currentStage);

  const isStageActive = (stageId: PipelineStage): boolean => {
    if (currentStage === 'idle' || currentStage === 'complete') return false;
    return currentStage === stageId;
  };

  const isStageCompleted = (stageId: PipelineStage): boolean => {
    const stageOrder: PipelineStage[] = [
      'wake_word',
      'listening',
      'transcribing',
      'llm_processing',
      'mcp_executing',
      'tts_speaking',
    ];

    const currentIndex = stageOrder.indexOf(currentStage);
    const nodeIndex = stageOrder.indexOf(stageId);

    return currentIndex > nodeIndex && currentStage !== 'idle';
  };

  return (
    <div className="glass-card p-6">
      <h2 className="text-xl font-bold mb-6 text-gradient">Pipeline Flow</h2>

      <div className="flex items-center justify-between gap-2">
        {pipelineNodes.map((node, index) => (
          <div key={node.id} className="flex items-center">
            {/* Node */}
            <motion.div
              className="relative"
              animate={{
                scale: isStageActive(node.id) ? [1, 1.1, 1] : 1,
              }}
              transition={{
                duration: 1.5,
                repeat: isStageActive(node.id) ? Infinity : 0,
              }}
            >
              <div
                className={`
                  relative w-16 h-16 rounded-full flex items-center justify-center
                  border-2 transition-all duration-300
                  ${
                    isStageActive(node.id)
                      ? `border-${node.color} bg-${node.color} bg-opacity-20 shadow-glow-${node.color}`
                      : isStageCompleted(node.id)
                      ? `border-${node.color} bg-${node.color} bg-opacity-10`
                      : 'border-dark-border bg-dark-card'
                  }
                `}
              >
                <div
                  className={`
                    transition-colors duration-300
                    ${
                      isStageActive(node.id) || isStageCompleted(node.id)
                        ? `text-${node.color}`
                        : 'text-text-secondary'
                    }
                  `}
                >
                  {node.icon}
                </div>

                {/* Pulse ring for active stage */}
                {isStageActive(node.id) && (
                  <motion.div
                    className={`absolute inset-0 rounded-full border-2 border-${node.color}`}
                    initial={{ scale: 1, opacity: 1 }}
                    animate={{ scale: 1.5, opacity: 0 }}
                    transition={{
                      duration: 1.5,
                      repeat: Infinity,
                    }}
                  />
                )}
              </div>

              {/* Label */}
              <div className="absolute -bottom-8 left-1/2 transform -translate-x-1/2 whitespace-nowrap">
                <span
                  className={`
                    text-xs font-medium
                    ${
                      isStageActive(node.id) || isStageCompleted(node.id)
                        ? 'text-text-primary'
                        : 'text-text-secondary'
                    }
                  `}
                >
                  {node.label}
                </span>
              </div>
            </motion.div>

            {/* Arrow connector */}
            {index < pipelineNodes.length - 1 && (
              <div className="flex-1 h-0.5 mx-2 relative">
                <div className="absolute inset-0 bg-dark-border" />
                {(isStageActive(pipelineNodes[index + 1].id) ||
                  isStageCompleted(pipelineNodes[index + 1].id)) && (
                  <motion.div
                    className={`absolute inset-0 bg-${pipelineNodes[index].color}`}
                    initial={{ scaleX: 0 }}
                    animate={{ scaleX: 1 }}
                    transition={{ duration: 0.5 }}
                    style={{ transformOrigin: 'left' }}
                  />
                )}
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Status message */}
      <div className="mt-12 text-center">
        <motion.p
          key={currentStage}
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-sm text-text-secondary"
        >
          {currentStage === 'idle' && 'Waiting for wake word...'}
          {currentStage === 'wake_word' && 'Wake word detected!'}
          {currentStage === 'listening' && 'Listening for command...'}
          {currentStage === 'transcribing' && 'Transcribing speech...'}
          {currentStage === 'llm_processing' && 'Processing with LLM...'}
          {currentStage === 'mcp_executing' && 'Executing MCP tool...'}
          {currentStage === 'tts_speaking' && 'Generating speech response...'}
          {currentStage === 'complete' && 'Command completed!'}
        </motion.p>
      </div>
    </div>
  );
};
