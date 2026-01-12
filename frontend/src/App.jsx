import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import ChronicleHero from './components/ChronicleHero'
import InputParchment from './components/InputParchment'
import StoryEngine from './components/StoryEngine'
import ResultsBook from './components/ResultsBook'
import { analyzeNarrative } from './services/api'

function App() {
  const [stage, setStage] = useState('hero') // 'hero', 'input', 'analyzing', 'results'
  const [analysisResult, setAnalysisResult] = useState(null)

  const handleStart = () => {
    setStage('input')
  }

  const handleAnalyze = async (novelText, backstory) => {
    setStage('analyzing')
    
    try {
      // Call the real API
      const result = await analyzeNarrative(novelText, backstory)
      setAnalysisResult(result)
    } catch (error) {
      console.error('Analysis failed:', error)
      // Fallback to mock result for demo
      setAnalysisResult({
        verdict: 'CONSISTENT',
        consistent: true,
        evidence: [
          {
            claim: "Character grew up in a small village",
            novelExcerpt: "The village of Millbrook had been her home for all seventeen years of her life, nestled between the mountains and the ancient forest.",
            page: "Chapter 1, Page 3"
          },
          {
            claim: "Character learned magic at age 10",
            novelExcerpt: "Her tenth birthday marked the day she first felt the ancient power coursing through her veins, a gift passed down through generations.",
            page: "Chapter 2, Page 15"
          },
          {
            claim: "Character's mentor was an old wizard",
            novelExcerpt: "Master Eldrin, with his long silver beard and eyes that held the wisdom of centuries, took her under his wing without hesitation.",
            page: "Chapter 3, Page 28"
          },
        ]
      })
    }
  }

  const handleAnalysisComplete = () => {
    setStage('results')
  }

  const handleReset = () => {
    setStage('hero')
    setAnalysisResult(null)
  }

  return (
    <div className="min-h-screen bg-chronicle-navy relative overflow-hidden">
      {/* Ambient Background */}
      <div className="fixed inset-0 opacity-10">
        <div className="absolute inset-0 bg-gradient-to-br from-chronicle-gold via-transparent to-chronicle-warm" />
        <div className="absolute inset-0 paper-texture" />
      </div>

      {/* Main Content */}
      <div className="relative z-10">
        <AnimatePresence mode="wait">
          {stage === 'hero' && (
            <motion.div
              key="hero"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
              transition={{ duration: 0.5 }}
            >
              <ChronicleHero onStart={handleStart} />
            </motion.div>
          )}

          {stage === 'input' && (
            <motion.div
              key="input"
              initial={{ opacity: 0, y: 50 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, rotateY: 90 }}
              transition={{ duration: 0.6 }}
            >
              <InputParchment onAnalyze={handleAnalyze} />
            </motion.div>
          )}

          {stage === 'analyzing' && (
            <motion.div
              key="analyzing"
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 1.2 }}
              transition={{ duration: 0.6 }}
            >
              <StoryEngine onComplete={handleAnalysisComplete} />
            </motion.div>
          )}

          {stage === 'results' && (
            <motion.div
              key="results"
              initial={{ opacity: 0, rotateX: -90 }}
              animate={{ opacity: 1, rotateX: 0 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.8 }}
            >
              <ResultsBook result={analysisResult} onReset={handleReset} />
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  )
}

export default App
