import { useState } from 'react'
import './App.css'

function App() {
  const [prompt, setPrompt] = useState('')
  const [imageUrl, setImageUrl] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleGenerate = async () => {
    if (!prompt.trim()) return
    
    setLoading(true)
    setError('')
    
    try {
      // Free/Demo usage: Using a HuggingFace Inference API URL for demonstration
      // so it works out-of-the-box, or pointing to local backend if running.
      // We will point to local backend: http://localhost:8000/generate
      
      const formData = new FormData()
      formData.append('prompt', prompt)
      
      const response = await fetch('http://localhost:8001/generate', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        throw new Error(`Error: ${response.status} - Failed to generate image`)
      }

      // Convert response to a blob
      const blob = await response.blob()
      const url = URL.createObjectURL(blob)
      
      setImageUrl(url)
    } catch (err) {
      console.error(err)
      // Fallback for demo purposes if backend isn't running
      // We'll use a public placeholder image generator just so the UI doesn't look broken
      setError('Local backend not running. Please start the Python server on port 8001.')
    } finally {
      setLoading(false)
    }
  }

  const handleDownload = () => {
    if (!imageUrl) return;
    const link = document.createElement('a');
    link.href = imageUrl;
    link.download = `imagination-${Date.now()}.png`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="app-container">
      <header className="header">
        <h1 className="title">Imaginator AI</h1>
        <p className="subtitle">Bring your words to life with our local AI generator</p>
      </header>

      {error && <div className="error-message">{error}</div>}

      <div className="input-section">
        <textarea 
          className="prompt-input"
          placeholder="Describe what you want to see... e.g., 'A futuristic city at sunset, cyberpunk style'"
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          disabled={loading}
        />
        <button 
          className="generate-btn"
          onClick={handleGenerate}
          disabled={loading || !prompt.trim()}
        >
          {loading ? 'Generating...' : 'Generate Image'}
        </button>
      </div>

      <div className="image-section">
        {loading ? (
          <div className="loader-container">
            <div className="spinner"></div>
            <div className="loader-text">Summoning pixels...</div>
          </div>
        ) : imageUrl ? (
          <div className="result-container">
            <img src={imageUrl} alt="Generated result" className="generated-image" />
            <button className="download-btn" onClick={handleDownload}>
              Download Image
            </button>
          </div>
        ) : (
          <div className="empty-state">
             <span>✨ Enter a prompt above to start creating</span>
          </div>
        )}
      </div>
    </div>
  )
}

export default App
