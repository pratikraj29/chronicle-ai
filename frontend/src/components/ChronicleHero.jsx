import { motion } from 'framer-motion'
import FloatingLetters from './FloatingLetters'

export default function ChronicleHero({ onStart }) {
  return (
    <div className="relative min-h-screen flex items-center justify-center overflow-hidden">
      {/* Floating Letters Background */}
      <FloatingLetters />
      
      {/* Light Beams */}
      <div className="absolute inset-0 opacity-20">
        <div className="absolute top-0 left-1/4 w-1 h-full bg-gradient-to-b from-chronicle-gold via-transparent to-transparent animate-pulse" />
        <div className="absolute top-0 right-1/3 w-1 h-full bg-gradient-to-b from-chronicle-gold via-transparent to-transparent animate-pulse delay-1000" />
      </div>

      {/* Main Content */}
      <motion.div
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 1.2, ease: "easeOut" }}
        className="relative z-10 text-center px-6"
      >
        {/* Title */}
        <motion.h1
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 1.5, delay: 0.3 }}
          className="font-serif text-7xl md:text-9xl font-bold mb-6 text-chronicle-parchment"
          style={{
            textShadow: '0 0 40px rgba(212, 175, 55, 0.3)',
          }}
        >
          Chronicle AI
        </motion.h1>

        {/* Subtitle */}
        <motion.p
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 1, delay: 1 }}
          className="font-serif text-2xl md:text-3xl text-chronicle-warm mb-12 italic"
        >
          Narratives under a microscope
        </motion.p>

        {/* Decorative Line */}
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: '12rem' }}
          transition={{ duration: 1, delay: 1.5 }}
          className="h-px bg-gradient-to-r from-transparent via-chronicle-gold to-transparent mx-auto mb-16"
        />

        {/* Start Button */}
        <motion.button
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 2 }}
          onClick={onStart}
          className="group relative px-12 py-5 text-xl font-serif font-semibold text-chronicle-navy bg-chronicle-parchment rounded-lg overflow-hidden transition-all duration-300 hover:shadow-glow-gold hover:scale-105"
        >
          {/* Ink Ripple Effect */}
          <span className="absolute inset-0 bg-chronicle-gold opacity-0 group-hover:opacity-20 transition-opacity duration-500" />
          <span className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-700">
            <span className="absolute inset-0 bg-chronicle-gold rounded-full blur-xl scale-0 group-hover:scale-150 group-hover:animate-ink-spread" />
          </span>
          
          <span className="relative z-10">Begin Your Analysis</span>
        </motion.button>

        {/* Scroll Hint */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: [0, 1, 0] }}
          transition={{ duration: 2, delay: 3, repeat: Infinity, repeatDelay: 1 }}
          className="absolute bottom-12 left-1/2 transform -translate-x-1/2"
        >
          <div className="text-chronicle-warm text-sm">↓</div>
        </motion.div>
      </motion.div>
    </div>
  )
}
