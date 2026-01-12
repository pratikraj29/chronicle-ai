import { motion, AnimatePresence } from 'framer-motion'
import { useEffect, useState } from 'react'

const stages = [
  { name: 'Reading', icon: '📖', description: 'Absorbing every word...' },
  { name: 'Remembering', icon: '🧠', description: 'Building memory chains...' },
  { name: 'Comparing', icon: '🔍', description: 'Seeking contradictions...' },
  { name: 'Reasoning', icon: '⚡', description: 'Applying causal logic...' },
  { name: 'Judging', icon: '⚖️', description: 'Rendering final verdict...' },
]

export default function StoryEngine({ onComplete }) {
  const [currentStage, setCurrentStage] = useState(0)
  const [particles, setParticles] = useState([])

  useEffect(() => {
    // Progress through stages
    const timer = setInterval(() => {
      setCurrentStage(prev => {
        if (prev < stages.length - 1) {
          return prev + 1
        } else {
          clearInterval(timer)
          setTimeout(() => onComplete(), 1500)
          return prev
        }
      })
    }, 2000)

    // Generate particles
    const particleInterval = setInterval(() => {
      setParticles(prev => [
        ...prev.slice(-20),
        {
          id: Date.now(),
          x: Math.random() * 100,
          y: Math.random() * 100,
        }
      ])
    }, 100)

    return () => {
      clearInterval(timer)
      clearInterval(particleInterval)
    }
  }, [onComplete])

  return (
    <div className="min-h-screen flex items-center justify-center overflow-hidden relative">
      {/* Animated Background */}
      <div className="absolute inset-0">
        {particles.map(particle => (
          <motion.div
            key={particle.id}
            initial={{ x: `${particle.x}%`, y: `${particle.y}%`, opacity: 0, scale: 0 }}
            animate={{ 
              y: '-20%',
              opacity: [0, 1, 0],
              scale: [0, 1, 0],
            }}
            transition={{ duration: 2, ease: 'easeOut' }}
            className="absolute w-1 h-1 bg-chronicle-gold rounded-full"
          />
        ))}
      </div>

      {/* Flying Pages */}
      <motion.div className="absolute inset-0 pointer-events-none">
        {Array.from({ length: 8 }).map((_, i) => (
          <motion.div
            key={i}
            initial={{ 
              x: '-10%',
              y: `${Math.random() * 100}%`,
              rotate: -45,
              opacity: 0 
            }}
            animate={{ 
              x: '110%',
              y: `${Math.random() * 100}%`,
              rotate: 45,
              opacity: [0, 0.3, 0],
            }}
            transition={{
              duration: 3,
              delay: i * 0.3,
              repeat: Infinity,
              repeatDelay: 2,
            }}
            className="absolute w-24 h-32 bg-chronicle-parchment rounded shadow-lg"
            style={{
              backgroundImage: 'linear-gradient(to bottom, transparent 0%, transparent 10%, rgba(0,0,0,0.1) 10%, rgba(0,0,0,0.1) 12%, transparent 12%)',
              backgroundSize: '100% 20px',
            }}
          />
        ))}
      </motion.div>

      {/* Central AI Core */}
      <div className="relative z-10">
        <motion.div
          initial={{ scale: 0, rotate: -180 }}
          animate={{ scale: 1, rotate: 0 }}
          transition={{ duration: 1, ease: 'easeOut' }}
          className="relative"
        >
          {/* Glowing Core */}
          <motion.div
            animate={{ 
              boxShadow: [
                '0 0 40px rgba(212, 175, 55, 0.4)',
                '0 0 80px rgba(212, 175, 55, 0.8)',
                '0 0 40px rgba(212, 175, 55, 0.4)',
              ]
            }}
            transition={{ duration: 2, repeat: Infinity }}
            className="w-32 h-32 rounded-full bg-gradient-to-br from-chronicle-gold to-chronicle-warm relative overflow-hidden"
          >
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 8, repeat: Infinity, ease: 'linear' }}
              className="absolute inset-0"
            >
              <div className="absolute inset-0 bg-gradient-to-tr from-transparent via-white/30 to-transparent" />
            </motion.div>
          </motion.div>

          {/* Timeline Stretching */}
          <motion.div
            initial={{ scaleX: 0 }}
            animate={{ scaleX: 1 }}
            transition={{ duration: 1.5, delay: 0.5 }}
            className="absolute top-1/2 left-1/2 transform -translate-y-1/2 w-[600px] h-1 bg-gradient-to-r from-transparent via-chronicle-gold to-transparent origin-center"
          />
        </motion.div>

        {/* Stage Indicators */}
        <div className="mt-20 flex justify-center gap-6">
          {stages.map((stage, i) => (
            <motion.div
              key={stage.name}
              initial={{ opacity: 0, y: 20 }}
              animate={{ 
                opacity: i <= currentStage ? 1 : 0.3,
                y: 0,
                scale: i === currentStage ? 1.1 : 1,
              }}
              transition={{ duration: 0.5, delay: i * 0.1 }}
              className="relative"
            >
              <motion.div
                animate={i === currentStage ? {
                  boxShadow: [
                    '0 0 0px rgba(212, 175, 55, 0)',
                    '0 0 30px rgba(212, 175, 55, 0.8)',
                    '0 0 0px rgba(212, 175, 55, 0)',
                  ]
                } : {}}
                transition={{ duration: 1.5, repeat: Infinity }}
                className="w-20 h-20 rounded-lg bg-chronicle-deep border-2 border-chronicle-gold/50 flex items-center justify-center text-4xl"
              >
                {stage.icon}
              </motion.div>
              <div className="text-center mt-3 text-sm font-serif text-chronicle-parchment">
                {stage.name}
              </div>
            </motion.div>
          ))}
        </div>

        {/* Current Stage Description */}
        <AnimatePresence mode="wait">
          <motion.div
            key={currentStage}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={{ duration: 0.5 }}
            className="text-center mt-12 text-xl text-chronicle-warm font-serif italic"
          >
            {stages[currentStage].description}
          </motion.div>
        </AnimatePresence>

        {/* Progress Bar */}
        <div className="mt-8 w-96 h-2 bg-chronicle-deep rounded-full overflow-hidden mx-auto">
          <motion.div
            initial={{ width: '0%' }}
            animate={{ width: `${((currentStage + 1) / stages.length) * 100}%` }}
            transition={{ duration: 0.8 }}
            className="h-full bg-gradient-to-r from-chronicle-gold to-chronicle-warm"
          />
        </div>
      </div>
    </div>
  )
}
