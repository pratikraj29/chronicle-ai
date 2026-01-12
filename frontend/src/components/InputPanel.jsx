import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { getExamples } from '../services/api'

export default function InputPanel({ onAnalyze, error }) {
  const [novelText, setNovelText] = useState('')
  const [backstory, setBackstory] = useState('')
  const [loading, setLoading] = useState(false)
  const [examples, setExamples] = useState(null)

  useEffect(() => {
    loadExamples()
  }, [])

  const loadExamples = async () => {
    const data = await getExamples()
    if (data) setExamples(data)
  }

  const handleSubmit = () => {
    if (novelText.trim().length < 100) {
      alert('Novel text must be at least 100 characters')
      return
    }
    if (backstory.trim().length < 50) {
      alert('Backstory must be at least 50 characters')
      return
    }
    setLoading(true)
    onAnalyze(novelText, backstory)
  }

  const loadExample = (type) => {
    if (!examples) return
    setNovelText(examples.narrative)
    setBackstory(type === 'consistent' ? examples.backstory_consistent : examples.backstory_inconsistent)
  }

  return (
    <div className="container mx-auto px-4 py-8">
      {error && (
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-6 p-4 glass-strong border-red-500 rounded-lg text-red-400 text-center"
        >
          ⚠️ {error}
        </motion.div>
      )}

      <div className="grid md:grid-cols-2 gap-6 mb-8">
        {/* Novel Input */}
        <motion.div
          className="glass-strong rounded-2xl p-6 hover:shadow-neon-blue transition-all duration-300 animate-float"
          initial={{ opacity: 0, x: -50 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.3 }}
          whileHover={{ scale: 1.02, y: -5 }}
        >
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-2xl font-bold text-neon-blue flex items-center gap-2">
              <span className="text-3xl">📖</span> Upload Novel
            </h3>
            <span className="text-sm text-gray-400">{novelText.length} chars</span>
          </div>
          
          <textarea
            value={novelText}
            onChange={(e) => setNovelText(e.target.value)}
            placeholder="Paste your full novel text here... The complete narrative will be analyzed for causal consistency."
            className="w-full h-80 bg-dark-bg/50 border border-white/10 rounded-lg p-4 text-white placeholder-gray-500 focus:outline-none focus:border-neon-blue focus:shadow-neon-blue transition-all resize-none"
          />
          
          <div className="mt-4 flex gap-2">
            <button
              onClick={() => {
                const input = document.createElement('input')
                input.type = 'file'
                input.accept = '.txt'
                input.onchange = (e) => {
                  const file = e.target.files[0]
                  const reader = new FileReader()
                  reader.onload = (e) => setNovelText(e.target.result)
                  reader.readAsText(file)
                }
                input.click()
              }}
              className="px-4 py-2 glass rounded-lg hover:bg-white/10 transition-all text-sm"
            >
              📁 Load File
            </button>
            <button
              onClick={() => setNovelText('')}
              className="px-4 py-2 glass rounded-lg hover:bg-white/10 transition-all text-sm"
            >
              🗑️ Clear
            </button>
          </div>
        </motion.div>

        {/* Backstory Input */}
        <motion.div
          className="glass-strong rounded-2xl p-6 hover:shadow-neon-purple transition-all duration-300 animate-float"
          initial={{ opacity: 0, x: 50 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.4 }}
          whileHover={{ scale: 1.02, y: -5 }}
          style={{ animationDelay: '0.5s' }}
        >
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-2xl font-bold text-neon-purple flex items-center gap-2">
              <span className="text-3xl">🎭</span> Hypothetical Backstory
            </h3>
            <span className="text-sm text-gray-400">{backstory.length} chars</span>
          </div>
          
          <textarea
            value={backstory}
            onChange={(e) => setBackstory(e.target.value)}
            placeholder="Paste the proposed character backstory here... The system will verify if this past can logically produce the character's observed actions."
            className="w-full h-80 bg-dark-bg/50 border border-white/10 rounded-lg p-4 text-white placeholder-gray-500 focus:outline-none focus:border-neon-purple focus:shadow-neon-purple transition-all resize-none"
          />
          
          <div className="mt-4 flex gap-2">
            <button
              onClick={() => {
                const input = document.createElement('input')
                input.type = 'file'
                input.accept = '.txt'
                input.onchange = (e) => {
                  const file = e.target.files[0]
                  const reader = new FileReader()
                  reader.onload = (e) => setBackstory(e.target.result)
                  reader.readAsText(file)
                }
                input.click()
              }}
              className="px-4 py-2 glass rounded-lg hover:bg-white/10 transition-all text-sm"
            >
              📁 Load File
            </button>
            <button
              onClick={() => setBackstory('')}
              className="px-4 py-2 glass rounded-lg hover:bg-white/10 transition-all text-sm"
            >
              🗑️ Clear
            </button>
          </div>
        </motion.div>
      </div>

      {/* Example Data Buttons */}
      {examples && (
        <motion.div
          className="flex justify-center gap-4 mb-8"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
        >
          <button
            onClick={() => loadExample('consistent')}
            className="px-6 py-3 glass rounded-lg hover:bg-green-500/20 hover:border-green-500/50 transition-all"
          >
            📝 Load Example: Consistent
          </button>
          <button
            onClick={() => loadExample('inconsistent')}
            className="px-6 py-3 glass rounded-lg hover:bg-red-500/20 hover:border-red-500/50 transition-all"
          >
            📝 Load Example: Inconsistent
          </button>
        </motion.div>
      )}

      {/* Run Analysis Button */}
      <motion.div
        className="text-center"
        initial={{ opacity: 0, scale: 0.8 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ delay: 0.8 }}
      >
        <button
          onClick={handleSubmit}
          disabled={loading || !novelText || !backstory}
          className="relative px-12 py-4 bg-gradient-to-r from-neon-blue to-neon-purple rounded-full text-white font-bold text-xl hover:shadow-neon-blue hover:scale-105 transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed ripple-button overflow-hidden group"
        >
          <span className="relative z-10 flex items-center gap-3">
            {loading ? (
              <>
                <div className="animate-spin h-6 w-6 border-2 border-white border-t-transparent rounded-full"></div>
                Processing...
              </>
            ) : (
              <>
                <span className="text-2xl">🚀</span>
                Run Analysis
              </>
            )}
          </span>
          <div className="absolute inset-0 bg-gradient-to-r from-neon-purple to-neon-blue opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
        </button>
        
        <p className="mt-4 text-gray-400 text-sm">
          Analysis typically takes 10-30 seconds
        </p>
      </motion.div>
    </div>
  )
}
