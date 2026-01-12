import { motion } from 'framer-motion'

export default function AnalysisProgress({ progress }) {
  const stages = ['Ingesting', 'Chunking', 'Retrieving', 'Reasoning', 'Deciding']

  return (
    <div className="min-h-screen flex items-center justify-center px-4">
      <motion.div
        className="glass-strong rounded-3xl p-12 max-w-3xl w-full"
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ duration: 0.5 }}
      >
        <h2 className="text-4xl font-bold text-center mb-8 neon-glow-blue">
          Analysis in Progress
        </h2>

        {/* Current Stage */}
        <div className="text-center mb-12">
          <motion.div
            className="text-6xl mb-4"
            animate={{ scale: [1, 1.2, 1] }}
            transition={{ duration: 1, repeat: Infinity }}
          >
            🔬
          </motion.div>
          <p className="text-2xl font-semibold text-neon-purple mb-2">
            {progress.stage}
          </p>
          <p className="text-gray-400">{progress.message}</p>
        </div>

        {/* Progress Bar */}
        <div className="mb-12">
          <div className="h-4 bg-dark-bg rounded-full overflow-hidden relative">
            <motion.div
              className="h-full bg-gradient-to-r from-neon-blue via-neon-purple to-neon-pink"
              initial={{ width: 0 }}
              animate={{ width: `${progress.progress}%` }}
              transition={{ duration: 0.5 }}
            />
            <motion.div
              className="absolute inset-0 bg-gradient-to-r from-transparent via-white to-transparent opacity-30"
              animate={{ x: ['-100%', '200%'] }}
              transition={{ duration: 1.5, repeat: Infinity }}
            />
          </div>
          <div className="flex justify-between mt-2 text-sm text-gray-400">
            <span>0%</span>
            <span className="font-bold text-neon-blue">{progress.progress}%</span>
            <span>100%</span>
          </div>
        </div>

        {/* Pipeline Stages */}
        <div className="grid grid-cols-5 gap-4">
          {stages.map((stage, index) => {
            const isActive = stage === progress.stage
            const isComplete = stages.indexOf(progress.stage) > index
            
            return (
              <motion.div
                key={stage}
                className={`text-center p-3 rounded-lg transition-all ${
                  isActive
                    ? 'glass-strong border-neon-blue shadow-neon-blue'
                    : isComplete
                    ? 'glass-strong border-neon-green'
                    : 'glass opacity-50'
                }`}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
              >
                <div className="text-2xl mb-1">
                  {isComplete ? '✅' : isActive ? '⚡' : '⏳'}
                </div>
                <p className={`text-xs font-semibold ${
                  isActive ? 'text-neon-blue' : isComplete ? 'text-neon-green' : 'text-gray-400'
                }`}>
                  {stage}
                </p>
              </motion.div>
            )
          })}
        </div>

        {/* Pulsing Indicator */}
        <div className="flex justify-center mt-12">
          <motion.div
            className="w-3 h-3 bg-neon-blue rounded-full"
            animate={{
              scale: [1, 1.5, 1],
              opacity: [1, 0.5, 1],
            }}
            transition={{ duration: 1.5, repeat: Infinity }}
          />
          <motion.div
            className="w-3 h-3 bg-neon-purple rounded-full mx-2"
            animate={{
              scale: [1, 1.5, 1],
              opacity: [1, 0.5, 1],
            }}
            transition={{ duration: 1.5, repeat: Infinity, delay: 0.3 }}
          />
          <motion.div
            className="w-3 h-3 bg-neon-pink rounded-full"
            animate={{
              scale: [1, 1.5, 1],
              opacity: [1, 0.5, 1],
            }}
            transition={{ duration: 1.5, repeat: Infinity, delay: 0.6 }}
          />
        </div>
      </motion.div>
    </div>
  )
}
