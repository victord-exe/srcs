import { motion, AnimatePresence } from 'framer-motion';
import { MessageSquare, Volume2 } from 'lucide-react';
import { useAppStore } from '../store';

export const TranscriptionDisplay = () => {
  const {
    transcriptionText,
    transcriptionFinal,
    llmResponse,
    currentStage,
    commandHistory,
  } = useAppStore();

  const isListening =
    currentStage === 'listening' || currentStage === 'transcribing';
  const isSpeaking = currentStage === 'tts_speaking';

  return (
    <div className="glass-card p-6 h-full flex flex-col">
      <h2 className="text-xl font-bold mb-4 text-gradient">Conversation</h2>

      <div className="flex-1 overflow-y-auto space-y-4 mb-4">
        {/* Command history */}
        {commandHistory.slice(-3).map((cmd) => (
          <div key={cmd.id} className="space-y-2">
            {/* User message */}
            <motion.div
              className="flex items-start gap-3"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
            >
              <div className="flex-shrink-0 w-8 h-8 rounded-full bg-accent-cyan bg-opacity-20 flex items-center justify-center">
                <MessageSquare className="w-4 h-4 text-accent-cyan" />
              </div>
              <div className="flex-1">
                <div className="text-xs text-text-secondary mb-1">You</div>
                <div className="bg-dark-bg p-3 rounded-lg text-sm text-text-primary">
                  {cmd.text}
                </div>
              </div>
            </motion.div>

            {/* Assistant response */}
            <motion.div
              className="flex items-start gap-3"
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
            >
              <div className="flex-shrink-0 w-8 h-8 rounded-full bg-accent-purple bg-opacity-20 flex items-center justify-center">
                <Volume2 className="w-4 h-4 text-accent-purple" />
              </div>
              <div className="flex-1">
                <div className="text-xs text-text-secondary mb-1">Assistant</div>
                <div className="bg-dark-bg p-3 rounded-lg text-sm text-text-primary">
                  {cmd.response}
                </div>
                {cmd.mcpCalls && cmd.mcpCalls.length > 0 && (
                  <div className="mt-2 flex flex-wrap gap-1">
                    {cmd.mcpCalls.map((call, idx) => (
                      <span
                        key={idx}
                        className="text-xs px-2 py-1 rounded bg-success bg-opacity-10 text-success font-mono"
                      >
                        {call.toolName}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </motion.div>
          </div>
        ))}

        {/* Current transcription */}
        <AnimatePresence>
          {(isListening || transcriptionText) && (
            <motion.div
              className="flex items-start gap-3"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -20 }}
            >
              <div className="flex-shrink-0 w-8 h-8 rounded-full bg-accent-cyan bg-opacity-20 flex items-center justify-center">
                <MessageSquare className="w-4 h-4 text-accent-cyan" />
              </div>
              <div className="flex-1">
                <div className="text-xs text-text-secondary mb-1 flex items-center gap-2">
                  You
                  {!transcriptionFinal && (
                    <motion.span
                      className="w-2 h-2 rounded-full bg-accent-cyan"
                      animate={{ opacity: [1, 0.3, 1] }}
                      transition={{ duration: 1.5, repeat: Infinity }}
                    />
                  )}
                </div>
                <div className="bg-dark-bg p-3 rounded-lg text-sm">
                  {transcriptionText ? (
                    <span className="text-text-primary">{transcriptionText}</span>
                  ) : (
                    <span className="text-text-secondary italic">
                      Listening...
                    </span>
                  )}
                  {!transcriptionFinal && transcriptionText && (
                    <motion.span
                      className="inline-block w-1 h-4 bg-accent-cyan ml-1"
                      animate={{ opacity: [1, 0] }}
                      transition={{ duration: 0.8, repeat: Infinity }}
                    />
                  )}
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Current LLM response */}
        <AnimatePresence>
          {(isSpeaking || llmResponse) && currentStage !== 'idle' && (
            <motion.div
              className="flex items-start gap-3"
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: 20 }}
            >
              <div className="flex-shrink-0 w-8 h-8 rounded-full bg-accent-purple bg-opacity-20 flex items-center justify-center">
                <Volume2 className="w-4 h-4 text-accent-purple" />
              </div>
              <div className="flex-1">
                <div className="text-xs text-text-secondary mb-1 flex items-center gap-2">
                  Assistant
                  {isSpeaking && (
                    <motion.span
                      className="w-2 h-2 rounded-full bg-accent-purple"
                      animate={{ opacity: [1, 0.3, 1] }}
                      transition={{ duration: 1.5, repeat: Infinity }}
                    />
                  )}
                </div>
                <div className="bg-dark-bg p-3 rounded-lg text-sm">
                  {llmResponse ? (
                    <span className="text-text-primary">{llmResponse}</span>
                  ) : (
                    <span className="text-text-secondary italic">
                      Thinking...
                    </span>
                  )}
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Empty state */}
      {commandHistory.length === 0 &&
        !transcriptionText &&
        !llmResponse &&
        currentStage === 'idle' && (
          <div className="flex-1 flex items-center justify-center text-center py-12">
            <div>
              <MessageSquare className="w-12 h-12 mx-auto mb-3 text-text-secondary opacity-50" />
              <p className="text-sm text-text-secondary">
                Say "Hey Jarvis" to start a conversation
              </p>
            </div>
          </div>
        )}
    </div>
  );
};
