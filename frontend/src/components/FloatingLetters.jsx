import { motion } from 'framer-motion'

export default function FloatingLetters() {
  const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'.split('')
  const randomLetters = Array.from({ length: 30 }, () => 
    letters[Math.floor(Math.random() * letters.length)]
  )

  return (
    <div className="absolute inset-0 overflow-hidden pointer-events-none">
      {randomLetters.map((letter, i) => (
        <motion.div
          key={i}
          initial={{
            x: Math.random() * window.innerWidth,
            y: -50,
            opacity: 0.1,
          }}
          animate={{
            y: window.innerHeight + 100,
            opacity: [0.1, 0.3, 0.1],
            rotate: [0, 360],
          }}
          transition={{
            duration: Math.random() * 20 + 15,
            repeat: Infinity,
            delay: Math.random() * 5,
            ease: 'linear',
          }}
          className="absolute font-serif text-4xl text-chronicle-gold"
          style={{
            left: `${Math.random() * 100}%`,
            filter: 'blur(1px)',
          }}
        >
          {letter}
        </motion.div>
      ))}
      
      {/* Dust Particles */}
      {Array.from({ length: 50 }).map((_, i) => (
        <motion.div
          key={`dust-${i}`}
          initial={{
            x: Math.random() * window.innerWidth,
            y: Math.random() * window.innerHeight,
          }}
          animate={{
            x: Math.random() * window.innerWidth,
            y: Math.random() * window.innerHeight,
            opacity: [0, 0.6, 0],
          }}
          transition={{
            duration: Math.random() * 10 + 10,
            repeat: Infinity,
            ease: 'easeInOut',
          }}
          className="absolute w-1 h-1 bg-chronicle-warm rounded-full blur-sm"
        />
      ))}
    </div>
  )
}
