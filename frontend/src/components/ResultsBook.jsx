import { motion, AnimatePresence } from 'framer-motion'
import { useState } from 'react'

export default function ResultsBook({ result, onReset }) {
  const [currentPage, setCurrentPage] = useState(0)
  const [showSummary, setShowSummary] = useState(true)
  
  const isConsistent = result?.verdict === 'CONSISTENT' || result?.consistent === true
  
  // Mock evidence for demonstration
  const evidence = result?.evidence || [
    {
      claim: "Character grew up in a small village",
      novelExcerpt: "The village of Millbrook had been her home for all seventeen years of her life, nestled between the mountains and the ancient forest where she would spend countless hours exploring.",
      page: "Chapter 1, Page 3",
      confidence: 0.95
    },
    {
      claim: "Character learned magic at age 10",
      novelExcerpt: "Her tenth birthday marked the day she first felt the ancient power coursing through her veins, a gift passed down through generations of her family line.",
      page: "Chapter 2, Page 15",
      confidence: 0.92
    },
    {
      claim: "Character's mentor was an old wizard",
      novelExcerpt: "Master Eldrin, with his long silver beard and eyes that held the wisdom of centuries, took her under his wing without hesitation, seeing the potential within.",
      page: "Chapter 3, Page 28",
      confidence: 0.88
    },
  ]

  const nextPage = () => {
    if (currentPage < evidence.length - 1) {
      setCurrentPage(prev => prev + 1)
    }
  }

  const prevPage = () => {
    if (currentPage > 0) {
      setCurrentPage(prev => prev - 1)
    }
  }

  return (
    <div className="min-h-screen py-12 px-4 overflow-hidden relative">
      {/* Animated Background with particles */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="absolute inset-0"
      >
        <div className={`absolute inset-0 ${isConsistent 
          ? 'bg-gradient-to-br from-chronicle-navy via-chronicle-deep to-chronicle-gold/20' 
          : 'bg-gradient-to-br from-chronicle-navy via-chronicle-red/20 to-chronicle-deep'}`} 
        />
        
        {/* Floating particles */}
        {Array.from({ length: 20 }).map((_, i) => (
          <motion.div
            key={i}
            initial={{ 
              x: Math.random() * window.innerWidth,
              y: Math.random() * window.innerHeight,
              opacity: 0 
            }}
            animate={{ 
              y: [null, Math.random() * window.innerHeight],
              opacity: [0, 0.3, 0],
            }}
            transition={{
              duration: Math.random() * 10 + 10,
              repeat: Infinity,
              ease: 'easeInOut',
            }}
            className={`absolute w-2 h-2 rounded-full ${isConsistent ? 'bg-chronicle-gold' : 'bg-chronicle-red'}`}
            style={{ left: `${Math.random() * 100}%` }}
          />
        ))}
      </motion.div>

      <div className="max-w-7xl mx-auto relative z-10">
        {/* Header Section with Verdict */}
        <AnimatePresence mode="wait">
          {showSummary && (
            <motion.div
              initial={{ opacity: 0, y: -50 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -30 }}
              transition={{ duration: 0.8, ease: 'easeOut' }}
              className="text-center mb-16"
            >
              {/* Verdict Badge */}
              <motion.div
                initial={{ scale: 0, rotate: -180 }}
                animate={{ scale: 1, rotate: 0 }}
                transition={{ duration: 1, type: 'spring', bounce: 0.5 }}
                className="inline-block mb-8"
              >
                <div className={`relative px-16 py-8 rounded-2xl ${
                  isConsistent 
                    ? 'bg-gradient-to-br from-chronicle-gold to-chronicle-warm' 
                    : 'bg-gradient-to-br from-chronicle-red to-red-900'
                } shadow-2xl`}>
                  
                  {/* Glow effect */}
                  <motion.div
                    animate={{ 
                      opacity: [0.5, 1, 0.5],
                      scale: [1, 1.05, 1],
                    }}
                    transition={{ duration: 2, repeat: Infinity }}
                    className={`absolute inset-0 rounded-2xl ${
                      isConsistent ? 'shadow-glow-gold' : 'shadow-glow-red'
                    }`}
                  />
                  
                  <div className="relative z-10">
                    <motion.div 
                      initial={{ scale: 0 }}
                      animate={{ scale: 1 }}
                      transition={{ delay: 0.3, type: 'spring' }}
                      className="text-7xl mb-4"
                    >
                      {isConsistent ? '✓' : '⚠'}
                    </motion.div>
                    <h2 className="font-serif text-5xl font-bold text-white mb-3">
                      {isConsistent ? 'Timeline Intact' : 'Narrative Conflict'}
                    </h2>
                    <p className="text-white/90 text-xl">
                      {isConsistent 
                        ? 'All claims align with the narrative' 
                        : 'Contradictions detected in the timeline'}
                    </p>
                  </div>
                </div>
              </motion.div>

              {/* Statistics */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.5 }}
                className="grid grid-cols-3 gap-6 max-w-3xl mx-auto mb-8"
              >
                <div className="bg-chronicle-deep/80 backdrop-blur-sm rounded-xl p-6 border border-chronicle-gold/30">
                  <div className="text-4xl font-bold text-chronicle-gold mb-2">
                    {evidence.length}
                  </div>
                  <div className="text-chronicle-parchment/70 text-sm font-serif">
                    Claims Analyzed
                  </div>
                </div>
                
                <div className="bg-chronicle-deep/80 backdrop-blur-sm rounded-xl p-6 border border-chronicle-gold/30">
                  <div className="text-4xl font-bold text-chronicle-gold mb-2">
                    {isConsistent ? evidence.length : 0}
                  </div>
                  <div className="text-chronicle-parchment/70 text-sm font-serif">
                    Verified
                  </div>
                </div>
                
                <div className="bg-chronicle-deep/80 backdrop-blur-sm rounded-xl p-6 border border-chronicle-gold/30">
                  <div className="text-4xl font-bold text-chronicle-gold mb-2">
                    {Math.round((evidence.reduce((acc, e) => acc + (e.confidence || 0.9), 0) / evidence.length) * 100)}%
                  </div>
                  <div className="text-chronicle-parchment/70 text-sm font-serif">
                    Avg. Confidence
                  </div>
                </div>
              </motion.div>

              <button
                onClick={() => setShowSummary(false)}
                className="text-chronicle-gold hover:text-chronicle-parchment transition-colors font-serif text-lg flex items-center gap-2 mx-auto"
              >
                View Detailed Evidence
                <motion.span
                  animate={{ y: [0, 5, 0] }}
                  transition={{ duration: 1.5, repeat: Infinity }}
                >
                  ↓
                </motion.span>
              </button>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Evidence Cards - Modern Card Layout */}
        {!showSummary && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.5 }}
          >
            <div className="flex justify-between items-center mb-8">
              <h3 className="font-serif text-4xl font-bold text-chronicle-parchment">
                Evidence Details
              </h3>
              <button
                onClick={() => setShowSummary(true)}
                className="text-chronicle-gold hover:text-chronicle-parchment transition-colors font-serif"
              >
                ← Back to Summary
              </button>
            </div>

            <div className="space-y-8">
              <AnimatePresence mode="wait">
                <motion.div
                  key={currentPage}
                  initial={{ opacity: 0, x: 100 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: -100 }}
                  transition={{ duration: 0.5 }}
                  className="bg-gradient-to-br from-chronicle-parchment to-chronicle-warm/30 rounded-2xl overflow-hidden shadow-2xl"
                >
                  {/* Card Header */}
                  <div className={`px-8 py-6 ${
                    isConsistent 
                      ? 'bg-gradient-to-r from-chronicle-gold to-chronicle-warm' 
                      : 'bg-gradient-to-r from-chronicle-red to-red-900'
                  }`}>
                    <div className="flex items-center justify-between">
                      <div>
                        <div className="text-white/70 text-sm font-serif mb-1">
                          Claim {currentPage + 1} of {evidence.length}
                        </div>
                        <div className="text-2xl font-bold text-white flex items-center gap-3">
                          {isConsistent ? '✓ Verified' : '✗ Contradiction'}
                          <span className="text-sm font-normal px-3 py-1 bg-white/20 rounded-full">
                            {Math.round((evidence[currentPage]?.confidence || 0.9) * 100)}% Confidence
                          </span>
                        </div>
                      </div>
                      <div className="text-white/50 text-sm">
                        {evidence[currentPage]?.page}
                      </div>
                    </div>
                  </div>

                  {/* Card Body */}
                  <div className="p-8 space-y-6">
                    {/* Backstory Claim */}
                    <div>
                      <div className="flex items-center gap-2 mb-3">
                        <div className="w-2 h-2 bg-chronicle-gold rounded-full"></div>
                        <h4 className="font-serif text-xl font-bold text-gray-900">
                          Backstory Claim
                        </h4>
                      </div>
                      <div className="bg-white/90 rounded-xl p-6 text-manuscript text-gray-900 border-l-4 border-chronicle-gold text-lg">
                        "{evidence[currentPage]?.claim}"
                      </div>
                    </div>

                    {/* Novel Evidence */}
                    <div>
                      <div className="flex items-center gap-2 mb-3">
                        <div className="w-2 h-2 bg-chronicle-warm rounded-full"></div>
                        <h4 className="font-serif text-xl font-bold text-gray-900">
                          Supporting Evidence from Novel
                        </h4>
                      </div>
                      <div className="bg-white/95 rounded-xl p-6 text-manuscript text-gray-900 italic border-l-4 border-chronicle-warm text-lg">
                        "{evidence[currentPage]?.novelExcerpt}"
                      </div>
                    </div>

                    {/* Analysis */}
                    {!isConsistent && (
                      <motion.div
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="bg-red-50 border-l-4 border-chronicle-red rounded-xl p-6"
                      >
                        <h4 className="font-serif text-lg font-bold text-red-700 mb-2 flex items-center gap-2">
                          <span>⚠</span> Inconsistency Detected
                        </h4>
                        <p className="text-gray-800 text-base">
                          The timeline of events described in the backstory does not align with the established narrative in the novel. There appears to be a temporal conflict that needs resolution.
                        </p>
                      </motion.div>
                    )}
                  </div>
                </motion.div>
              </AnimatePresence>

              {/* Navigation */}
              <div className="flex items-center justify-between">
                <button
                  onClick={prevPage}
                  disabled={currentPage === 0}
                  className="group flex items-center gap-2 px-8 py-4 bg-chronicle-parchment text-chronicle-navy font-serif text-lg rounded-xl hover:bg-chronicle-gold transition-all duration-300 disabled:opacity-30 disabled:cursor-not-allowed hover:shadow-glow-gold hover:scale-105 disabled:hover:scale-100"
                >
                  <motion.span
                    animate={{ x: [-2, 0, -2] }}
                    transition={{ duration: 1.5, repeat: Infinity }}
                  >
                    ←
                  </motion.span>
                  Previous Claim
                </button>

                {/* Page Indicators */}
                <div className="flex gap-2">
                  {evidence.map((_, idx) => (
                    <button
                      key={idx}
                      onClick={() => setCurrentPage(idx)}
                      className={`w-3 h-3 rounded-full transition-all duration-300 ${
                        idx === currentPage 
                          ? 'bg-chronicle-gold w-8' 
                          : 'bg-chronicle-parchment/30 hover:bg-chronicle-parchment/50'
                      }`}
                    />
                  ))}
                </div>

                <button
                  onClick={nextPage}
                  disabled={currentPage === evidence.length - 1}
                  className="group flex items-center gap-2 px-8 py-4 bg-chronicle-parchment text-chronicle-navy font-serif text-lg rounded-xl hover:bg-chronicle-gold transition-all duration-300 disabled:opacity-30 disabled:cursor-not-allowed hover:shadow-glow-gold hover:scale-105 disabled:hover:scale-100"
                >
                  Next Claim
                  <motion.span
                    animate={{ x: [0, 2, 0] }}
                    transition={{ duration: 1.5, repeat: Infinity }}
                  >
                    →
                  </motion.span>
                </button>
              </div>
            </div>
          </motion.div>
        )}

        {/* Action Buttons */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 1 }}
          className="text-center mt-16 space-y-4"
        >
          <div className="flex gap-4 justify-center flex-wrap">
            <button
              onClick={onReset}
              className="group px-10 py-5 bg-chronicle-gold text-chronicle-navy font-serif text-xl rounded-xl hover:shadow-glow-gold hover:scale-105 transition-all duration-300 flex items-center gap-3"
            >
              <span>🔄</span>
              Analyze Another Story
            </button>
            
            <button
              className="px-10 py-5 bg-chronicle-parchment/10 backdrop-blur-sm border-2 border-chronicle-gold text-chronicle-parchment font-serif text-xl rounded-xl hover:bg-chronicle-parchment/20 hover:scale-105 transition-all duration-300 flex items-center gap-3"
            >
              <span>📥</span>
              Download Report
            </button>
          </div>
        </motion.div>
      </div>
    </div>
  )
}
