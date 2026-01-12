import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'

export default function ResultsScreen({ data, onReset }) {
  const [expandedEvidence, setExpandedEvidence] = useState(null)
  const isConsistent = data.prediction === 1

  const toggleEvidence = (index) => {
    setExpandedEvidence(expandedEvidence === index ? null : index)
  }

  return (
    <div className="min-h-screen px-4 py-12">
      <div className="container mx-auto max-w-6xl">
        {/* Header with Reset Button */}
        <div className="flex justify-between items-center mb-8">
          <motion.h2
            className="text-3xl font-bold neon-glow-blue"
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
          >
            Analysis Results
          </motion.h2>
          
          <motion.button
            onClick={onReset}
            className="px-6 py-3 glass rounded-lg hover:bg-white/10 transition-all"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            ← New Analysis
          </motion.button>
        </div>

        {/* Main Verdict Card */}
        <motion.div
          className={`glass-strong rounded-3xl p-12 mb-8 text-center ${
            isConsistent
              ? 'border-2 border-neon-green shadow-neon-green'
              : 'border-2 border-red-500 shadow-neon-red'
          }`}
          initial={{ scale: 0.8, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          transition={{ type: 'spring', duration: 0.8 }}
        >
          <motion.div
            className="text-8xl mb-6"
            initial={{ scale: 0 }}
            animate={{ scale: 1, rotate: 360 }}
            transition={{ delay: 0.3, type: 'spring', duration: 1 }}
          >
            {isConsistent ? '✅' : '❌'}
          </motion.div>
          
          <h1 className={`text-5xl font-bold mb-4 ${
            isConsistent ? 'neon-glow-green' : 'neon-glow-red'
          }`}>
            {data.label}
          </h1>
          
          <p className="text-xl text-gray-300 mb-8">
            {isConsistent
              ? 'The proposed backstory demonstrates causal coherence with the narrative.'
              : 'The backstory exhibits causal inconsistencies with the character\'s arc.'}
          </p>

          {/* Confidence Meter */}
          <div className="max-w-md mx-auto">
            <div className="flex justify-between mb-2">
              <span className="text-sm text-gray-400">Confidence</span>
              <span className="text-2xl font-bold text-neon-blue">{data.confidence}%</span>
            </div>
            <div className="h-6 bg-dark-bg rounded-full overflow-hidden relative">
              <motion.div
                className={`h-full ${
                  isConsistent
                    ? 'bg-gradient-to-r from-green-400 to-neon-green'
                    : 'bg-gradient-to-r from-red-500 to-red-700'
                }`}
                initial={{ width: 0 }}
                animate={{ width: `${data.confidence}%` }}
                transition={{ delay: 0.5, duration: 1, type: 'spring' }}
              />
            </div>
          </div>
        </motion.div>

        {/* Statistics Grid */}
        <div className="grid md:grid-cols-4 gap-4 mb-8">
          {[
            { label: 'Total Claims', value: data.statistics.total_claims, icon: '📋', color: 'blue' },
            { label: 'Supported', value: data.statistics.supported_claims, icon: '✅', color: 'green' },
            { label: 'Contradicted', value: data.statistics.contradicted_claims, icon: '❌', color: 'red' },
            { label: 'Neutral', value: data.statistics.neutral_claims, icon: '○', color: 'yellow' },
          ].map((stat, index) => (
            <motion.div
              key={stat.label}
              className="glass-strong rounded-xl p-6 text-center hover:scale-105 transition-transform"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 * index }}
            >
              <div className="text-4xl mb-2">{stat.icon}</div>
              <div className={`text-3xl font-bold mb-1 text-neon-${stat.color}`}>
                {stat.value}
              </div>
              <div className="text-sm text-gray-400">{stat.label}</div>
            </motion.div>
          ))}
        </div>

        {/* Evidence Viewer */}
        <motion.div
          className="glass-strong rounded-2xl p-6"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
        >
          <h3 className="text-2xl font-bold mb-6 neon-glow-purple flex items-center gap-2">
            <span>🔍</span> Evidence Viewer
            <span className="text-sm font-normal text-gray-400 ml-auto">
              {data.evidence?.length || 0} claims analyzed
            </span>
          </h3>

          {data.evidence && data.evidence.length > 0 ? (
            <div className="space-y-4">
              <div className="mb-4 p-4 glass rounded-lg">
                <p className="text-sm text-gray-300">
                  💡 <strong>How to read:</strong> Each card shows a claim from the backstory, 
                  the corresponding evidence from the novel, and whether that evidence supports, 
                  contradicts, or is neutral toward the claim.
                </p>
              </div>
              
              {data.evidence.map((item, index) => (
                <motion.div
                  key={index}
                  className="glass rounded-lg overflow-hidden"
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.7 + index * 0.1 }}
                >
                  <button
                    onClick={() => toggleEvidence(index)}
                    className="w-full p-4 flex items-center justify-between hover:bg-white/5 transition-all"
                  >
                    <div className="flex items-center gap-3 flex-1 text-left">
                      <div className="flex-shrink-0">
                        <span className="text-3xl">
                          {item.verdict === 'supports' ? '✅' : 
                           item.verdict === 'contradicts' ? '❌' : '○'}
                        </span>
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 mb-1">
                          <span className={`px-2 py-1 rounded text-xs font-semibold ${
                            item.verdict === 'supports' ? 'bg-green-500/20 text-neon-green' :
                            item.verdict === 'contradicts' ? 'bg-red-500/20 text-red-400' :
                            'bg-yellow-500/20 text-yellow-400'
                          }`}>
                            {item.verdict.toUpperCase()}
                          </span>
                          <span className="text-xs text-gray-500">
                            #{index + 1}
                          </span>
                        </div>
                        <p className="font-semibold text-white truncate pr-4">{item.claim}</p>
                        <p className={`text-sm mt-1 ${
                          item.verdict === 'supports' ? 'text-neon-green' :
                          item.verdict === 'contradicts' ? 'text-red-400' :
                          'text-yellow-400'
                        }`}>
                          Confidence: {Math.round(item.confidence * 100)}%
                        </p>
                      </div>
                    </div>
                    <motion.span
                      animate={{ rotate: expandedEvidence === index ? 180 : 0 }}
                      transition={{ duration: 0.3 }}
                      className="text-2xl text-gray-400 flex-shrink-0"
                    >
                      ▼
                    </motion.span>
                  </button>

                  <AnimatePresence>
                    {expandedEvidence === index && (
                      <motion.div
                        initial={{ height: 0, opacity: 0 }}
                        animate={{ height: 'auto', opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        transition={{ duration: 0.3 }}
                        className="border-t border-white/10"
                      >
                        <div className="p-4 bg-dark-bg/50">
                          <div className="mb-3">
                            <p className="text-sm text-gray-300 mb-2 font-semibold flex items-center gap-2">
                              📖 Evidence from Novel:
                            </p>
                            <div className="bg-dark-bg/80 p-4 rounded border-l-4 border-neon-blue">
                              <p className="text-gray-300 italic leading-relaxed">
                                "{item.excerpt}"
                              </p>
                            </div>
                          </div>
                          
                          <div className="mt-3 flex items-center justify-between text-xs text-gray-500">
                            <span>Analysis Method: Semantic Similarity + Causal Reasoning</span>
                            <span className="flex items-center gap-1">
                              <span className="inline-block w-2 h-2 rounded-full bg-neon-blue animate-pulse"></span>
                              AI-Generated
                            </span>
                          </div>
                        </div>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </motion.div>
              ))}
            </div>
          ) : (
            <div className="text-center py-12">
              <div className="text-6xl mb-4 opacity-50">🔍</div>
              <p className="text-gray-400 mb-2">No detailed evidence available</p>
              <p className="text-sm text-gray-500">
                The analysis completed but evidence extraction is still processing.
                This may occur with very short texts or when claims cannot be mapped to specific passages.
              </p>
            </div>
          )}
        </motion.div>

        {/* Metadata */}
        <motion.div
          className="mt-8 text-center text-sm text-gray-500"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1 }}
        >
          <p>Story ID: {data.story_id} • Processing Time: {data.processing_time}s</p>
          <p className="mt-2">Global Score: {data.global_score.toFixed(4)}</p>
        </motion.div>
      </div>
    </div>
  )
}
