import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

export const analyzeNarrative = async (novelText, backstory) => {
  try {
    const response = await api.post('/analyze', {
      novel_text: novelText,
      backstory: backstory
    })
    return response.data
  } catch (error) {
    if (error.response) {
      throw new Error(error.response.data.detail || 'Analysis failed')
    } else if (error.request) {
      throw new Error('Cannot connect to analysis server. Please ensure the backend is running.')
    } else {
      throw new Error('An unexpected error occurred')
    }
  }
}

export const getExamples = async () => {
  try {
    const response = await api.get('/examples')
    return response.data
  } catch (error) {
    console.error('Failed to load examples:', error)
    return null
  }
}

export const healthCheck = async () => {
  try {
    const response = await api.get('/health')
    return response.data
  } catch (error) {
    return { status: 'offline' }
  }
}

export default api
