# Narrative Consistency Engine

A production-ready full-stack AI web application that validates whether a character's backstory is causally consistent with a full novel.

## 🎯 Overview

This system uses advanced NLP and causal reasoning to analyze:
- **Input**: Full novel text + Hypothetical character backstory
- **Output**: Binary prediction (Consistent/Contradiction) with evidence and confidence scores

## 🏗️ Architecture

### Frontend
- **React 18** with Vite
- **TailwindCSS** for styling
- **Framer Motion** for animations
- **Glassmorphism** UI design
- **Axios** for API communication

### Backend
- **FastAPI** (Python)
- **Sentence Transformers** for embeddings
- **Vector Store** for semantic search
- **Custom Reasoning Engine** for causal validation
- **CORS** enabled for local development

## 📦 Prerequisites

- **Node.js** 18+ and npm
- **Python** 3.9+
- **Git**

## 🚀 Installation & Setup

### 1. Install Backend Dependencies

```bash
# Navigate to project root
cd "c:\jupyter notebook\nov"

# Install Python dependencies (if not already installed)
pip install -r requirements.txt

# Install FastAPI dependencies
pip install fastapi uvicorn[standard] pydantic python-multipart
```

### 2. Install Frontend Dependencies

```bash
# Navigate to frontend directory
cd frontend

# Install Node dependencies
npm install
```

## 🎮 Running the Application

### Step 1: Start the Backend API

Open a terminal and run:

```bash
# From project root directory
cd "c:\jupyter notebook\nov\backend"

# Start FastAPI server
python api.py
```

The API will start at: **http://localhost:8000**

You can verify it's running by visiting:
- Health check: http://localhost:8000/health
- API docs: http://localhost:8000/docs

### Step 2: Start the Frontend

Open a **new terminal** and run:

```bash
# From frontend directory
cd "c:\jupyter notebook\nov\frontend"

# Start Vite development server
npm run dev
```

The web app will open automatically at: **http://localhost:5173**

## 📱 Using the Application

### Home Screen
1. **Upload Novel**: Paste or upload your full novel text (100+ characters)
2. **Paste Backstory**: Enter the hypothetical character backstory (50+ characters)
3. Click **"Run Analysis"** button

### Progress Screen
Watch the AI pipeline in real-time:
- Ingesting → Chunking → Retrieving → Reasoning → Deciding
- Live progress bar with percentage
- Stage-by-stage status indicators

### Results Screen
View comprehensive analysis:
- **✅ Consistent** or **❌ Contradiction Detected** badge
- **Confidence meter** (0-100%)
- **Statistics**: Total claims, supported, contradicted, neutral
- **Evidence Viewer**: Expandable cards showing:
  - Each backstory claim
  - Matching novel excerpts
  - Verdict (supports/contradicts/neutral)
  - Confidence scores

## 🧪 Testing with Examples

The app includes built-in examples:

1. Click **"Load Example: Consistent"** for a valid backstory
2. Click **"Load Example: Inconsistent"** for a contradictory backstory
3. Click **"Run Analysis"** to see the system in action

## 🎨 UI/UX Features

- **Glassmorphism**: Frosted glass effects on all cards
- **Neon Glows**: Blue, purple, pink, green accent colors
- **Animations**:
  - Floating cards on hover
  - Page transitions
  - Ripple effects on buttons
  - Pulsing progress indicators
  - Fade-in text with delays
- **Fully Responsive**: Works on mobile, tablet, laptop, desktop
- **Particles Background**: Animated particle network effect

## 📡 API Endpoints

### `POST /analyze`
Analyze narrative consistency

**Request:**
```json
{
  "novel_text": "Full novel content...",
  "backstory": "Character backstory...",
  "story_id": "optional-id"
}
```

**Response:**
```json
{
  "prediction": 1,
  "label": "Consistent",
  "confidence": 87.5,
  "global_score": 0.875,
  "evidence": [
    {
      "claim": "Character was born in Portland",
      "excerpt": "Sarah grew up in Portland...",
      "verdict": "supports",
      "confidence": 0.92
    }
  ],
  "statistics": {
    "total_claims": 5,
    "supported_claims": 4,
    "contradicted_claims": 0,
    "neutral_claims": 1
  },
  "story_id": "story_20260112_143025",
  "processing_time": 12.34
}
```

### `GET /examples`
Get example data for testing

### `GET /health`
Health check endpoint

## 🛠️ Development

### Frontend Development
```bash
cd frontend
npm run dev      # Start dev server
npm run build    # Build for production
npm run preview  # Preview production build
```

### Backend Development
```bash
cd backend
python api.py    # Start API with auto-reload
```

## 📂 Project Structure

```
nov/
├── backend/
│   ├── api.py              # FastAPI application
│   └── requirements.txt    # Backend dependencies
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Hero.jsx
│   │   │   ├── InputPanel.jsx
│   │   │   ├── AnalysisProgress.jsx
│   │   │   ├── ResultsScreen.jsx
│   │   │   └── ParticlesBackground.jsx
│   │   ├── services/
│   │   │   └── api.js      # API client
│   │   ├── App.jsx         # Main component
│   │   ├── main.jsx        # Entry point
│   │   └── index.css       # Global styles
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── postcss.config.js
├── reasoning/              # Existing reasoning modules
├── retrieval/              # Existing retrieval modules
├── models/                 # Existing embedding models
├── ingestion/              # Existing data ingestion
└── run_pipeline.py         # Core pipeline logic
```

## 🎯 Key Features

1. **Causal Reasoning**: Not just similarity matching - deep narrative logic analysis
2. **Full Novel Processing**: Handles 100k+ word novels without summarization
3. **Evidence-Based**: Every verdict backed by specific text excerpts
4. **Real-Time Progress**: Live pipeline visualization
5. **Beautiful UI**: Modern, animated, responsive design
6. **Production-Ready**: Error handling, validation, CORS, API docs

## 🔧 Troubleshooting

### Backend won't start
- Ensure all Python dependencies are installed: `pip install -r requirements.txt`
- Check port 8000 is not in use
- Verify Python version is 3.9+

### Frontend won't start
- Delete `node_modules` and run `npm install` again
- Check Node.js version is 18+
- Ensure port 5173 is available

### API connection failed
- Verify backend is running at http://localhost:8000
- Check CORS settings in `backend/api.py`
- Check browser console for errors

### Analysis fails
- Ensure novel text is at least 100 characters
- Ensure backstory is at least 50 characters
- Check backend logs for detailed error messages

## 📝 License

This project is part of a research system for narrative consistency validation.

## 👨‍💻 Author

Built as a production-ready AI research platform.

---

**Enjoy analyzing narrative consistency!** 🚀📚
