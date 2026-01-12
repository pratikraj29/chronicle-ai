import { motion } from 'framer-motion'
import { useState } from 'react'

export default function InputParchment({ onAnalyze }) {
  const [novelText, setNovelText] = useState('')
  const [backstory, setBackstory] = useState('')
  const [novelFile, setNovelFile] = useState(null)

  const handleFileUpload = (e) => {
    const file = e.target.files[0]
    if (file) {
      setNovelFile(file)
      const reader = new FileReader()
      reader.onload = (event) => {
        setNovelText(event.target.result)
      }
      reader.readAsText(file)
    }
  }

  const handleSubmit = () => {
    if (novelText && backstory) {
      onAnalyze(novelText, backstory)
    }
  }

  const wordCount = (text) => text.trim().split(/\s+/).filter(w => w).length

  return (
    <div className="min-h-screen py-12 px-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          className="text-center mb-16"
        >
          <h2 className="font-serif text-6xl md:text-7xl font-bold text-chronicle-parchment mb-4">
            Unveil the Timeline
          </h2>
          <p className="text-chronicle-warm text-xl">
            Submit your narrative and backstory for temporal analysis
          </p>
        </motion.div>

        <div className="grid lg:grid-cols-2 gap-12 mb-12">
          {/* Novel Upload Panel */}
          <motion.div
            initial={{ opacity: 0, x: -30 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.8, delay: 0.2 }}
          >
            <div className="bg-gradient-to-br from-chronicle-parchment to-white rounded-2xl shadow-2xl overflow-hidden border-2 border-chronicle-gold/50 hover:shadow-glow-gold transition-all duration-500">
              {/* Header */}
              <div className="bg-gradient-to-r from-chronicle-gold to-chronicle-warm px-8 py-6">
                <div className="flex items-center gap-4">
                  <span className="text-5xl">📖</span>
                  <div>
                    <h3 className="font-serif text-3xl font-bold text-white">
                      Your Novel
                    </h3>
                    <p className="text-white/90">The source of truth</p>
                  </div>
                </div>
                {novelText && (
                  <div className="mt-4 text-white/90 font-serif">
                    📊 {wordCount(novelText)} words loaded
                  </div>
                )}
              </div>

              {/* Content */}
              <div className="p-8 space-y-6">
                {/* File Upload */}
                <label className="block">
                  <input
                    type="file"
                    accept=".txt,.doc,.docx"
                    onChange={handleFileUpload}
                    className="hidden"
                  />
                  <motion.div
                    whileHover={{ scale: 1.02 }}
                    className="border-2 border-dashed border-chronicle-gold/50 rounded-xl p-10 text-center cursor-pointer bg-chronicle-gold/5 hover:bg-chronicle-gold/10 hover:border-chronicle-gold transition-all duration-300"
                  >
                    {novelFile ? (
                      <div>
                        <div className="text-5xl mb-3">✅</div>
                        <div className="font-serif text-xl font-bold text-green-700 mb-2">
                          {novelFile.name}
                        </div>
                        <div className="text-sm text-gray-600">
                          {(novelFile.size / 1024).toFixed(1)} KB • Click to replace
                        </div>
                      </div>
                    ) : (
                      <div>
                        <div className="text-5xl mb-3">📁</div>
                        <div className="font-serif text-lg font-semibold text-gray-700 mb-1">
                          Drop your file here
                        </div>
                        <div className="text-sm text-gray-500">
                          or click to browse (.txt, .doc, .docx)
                        </div>
                      </div>
                    )}
                  </motion.div>
                </label>

                {/* Divider */}
                <div className="flex items-center gap-4">
                  <div className="flex-1 h-px bg-chronicle-gold/30"></div>
                  <span className="text-gray-500 font-serif text-sm">or paste text</span>
                  <div className="flex-1 h-px bg-chronicle-gold/30"></div>
                </div>

                {/* Text Area */}
                <div className="relative">
                  <textarea
                    value={novelText}
                    onChange={(e) => setNovelText(e.target.value)}
                    placeholder="Paste your complete novel text here..."
                    className="w-full h-48 p-5 bg-amber-50/80 border-2 border-gray-300 rounded-xl text-gray-900 placeholder-gray-500 font-serif text-base resize-none focus:outline-none focus:border-chronicle-gold focus:ring-2 focus:ring-chronicle-gold/20 transition-all"
                  />
                  {novelText && (
                    <div className="absolute bottom-3 right-3 bg-chronicle-gold text-white px-3 py-1 rounded-full text-xs font-semibold">
                      {wordCount(novelText)} words
                    </div>
                  )}
                </div>
              </div>
            </div>
          </motion.div>

          {/* Backstory Panel */}
          <motion.div
            initial={{ opacity: 0, x: 30 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.8, delay: 0.4 }}
          >
            <div className="bg-gradient-to-br from-chronicle-parchment to-white rounded-2xl shadow-2xl overflow-hidden border-2 border-chronicle-warm/50 hover:shadow-glow-gold transition-all duration-500">
              {/* Header */}
              <div className="bg-gradient-to-r from-chronicle-warm to-chronicle-gold px-8 py-6">
                <div className="flex items-center gap-4">
                  <span className="text-5xl">🔍</span>
                  <div>
                    <h3 className="font-serif text-3xl font-bold text-white">
                      Backstory Claims
                    </h3>
                    <p className="text-white/90">Events to verify</p>
                  </div>
                </div>
                {backstory && (
                  <div className="mt-4 text-white/90 font-serif">
                    📊 {wordCount(backstory)} words
                  </div>
                )}
              </div>

              {/* Content */}
              <div className="p-8">
                <div className="relative">
                  <textarea
                    value={backstory}
                    onChange={(e) => setBackstory(e.target.value)}
                    placeholder="Enter the character's backstory or timeline claims to verify...

Example:
Sarah grew up in the coastal village of Millbrook. At age 12, she discovered her magical abilities when she accidentally made flowers bloom in winter. Her mentor, the ancient wizard Eldrin, trained her for five years before the great war..."
                    className="w-full h-96 p-5 bg-amber-50/80 border-2 border-gray-300 rounded-xl text-gray-900 placeholder-gray-500 font-serif text-base resize-none focus:outline-none focus:border-chronicle-warm focus:ring-2 focus:ring-chronicle-warm/20 transition-all leading-relaxed"
                  />
                  {backstory && (
                    <div className="absolute bottom-3 right-3 bg-chronicle-warm text-white px-3 py-1 rounded-full text-xs font-semibold">
                      {wordCount(backstory)} words
                    </div>
                  )}
                </div>

                {/* Tip */}
                <div className="mt-4 p-4 bg-blue-50 border-l-4 border-blue-500 rounded-lg">
                  <div className="flex gap-3">
                    <span className="text-xl">💡</span>
                    <div className="text-sm text-gray-700">
                      <strong>Tip:</strong> Include specific dates, ages, locations, and events for the most accurate analysis.
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </motion.div>
        </div>

        {/* Analyze Button */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.6 }}
          className="text-center"
        >
          <motion.button
            onClick={handleSubmit}
            disabled={!novelText || !backstory}
            whileHover={{ scale: !novelText || !backstory ? 1 : 1.05 }}
            whileTap={{ scale: !novelText || !backstory ? 1 : 0.95 }}
            className="group relative px-16 py-6 text-2xl font-serif font-bold text-white bg-gradient-to-r from-chronicle-gold to-chronicle-warm rounded-xl shadow-2xl overflow-hidden transition-all duration-300 hover:shadow-glow-gold disabled:opacity-40 disabled:cursor-not-allowed"
          >
            <motion.div
              className="absolute inset-0 bg-gradient-to-r from-chronicle-warm to-chronicle-gold"
              animate={{ x: ['-100%', '100%'] }}
              transition={{ duration: 3, repeat: Infinity, ease: 'linear' }}
              style={{ opacity: 0.3 }}
            />
            
            <span className="relative z-10 flex items-center gap-3">
              <span>🔮</span>
              <span>Analyze the Timeline</span>
              <motion.span
                animate={{ x: [0, 5, 0] }}
                transition={{ duration: 1.5, repeat: Infinity }}
              >
                →
              </motion.span>
            </span>
          </motion.button>

          {(!novelText || !backstory) && (
            <motion.p
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="mt-6 text-chronicle-warm font-serif text-lg"
            >
              {!novelText && !backstory 
                ? 'Please provide both novel and backstory to proceed'
                : !novelText 
                  ? 'Novel text required'
                  : 'Backstory required'
              }
            </motion.p>
          )}
        </motion.div>
      </div>
    </div>
  )
}
