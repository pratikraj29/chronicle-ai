import { motion } from 'framer-motion'

export default function Hero() {
  return (
    <div className="container mx-auto px-4 pt-20 pb-12 text-center">
      <motion.div
        initial={{ opacity: 0, y: -50 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, delay: 0.2 }}
      >
        <h1 className="text-6xl md:text-8xl font-bold mb-6 neon-glow-blue">
          Narrative Consistency Engine
        </h1>
        
        <motion.p
          className="text-xl md:text-2xl text-gray-300 mb-8 max-w-3xl mx-auto"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5, duration: 0.8 }}
        >
          Test whether a character's <span className="text-neon-purple font-semibold">past</span> can produce their{' '}
          <span className="text-neon-blue font-semibold">future</span>
        </motion.p>

        <motion.div
          className="flex justify-center gap-4 mb-12"
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.7, duration: 0.5 }}
        >
          <div className="glass px-6 py-3 rounded-full">
            <span className="text-neon-green">●</span> AI Research Lab
          </div>
          <div className="glass px-6 py-3 rounded-full">
            <span className="text-neon-blue">●</span> Causal Reasoning
          </div>
          <div className="glass px-6 py-3 rounded-full">
            <span className="text-neon-purple">●</span> Deep Analysis
          </div>
        </motion.div>
      </motion.div>
    </div>
  )
}
