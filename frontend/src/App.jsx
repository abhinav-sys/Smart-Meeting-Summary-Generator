import React, { useState } from 'react'
import MeetingInput from './components/MeetingInput'
import SummaryDisplay from './components/SummaryDisplay'
import './App.css'

function App() {
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [processingTime, setProcessingTime] = useState(null)
  const [currentTranscript, setCurrentTranscript] = useState('')
  const [useRAG, setUseRAG] = useState(false)

  const handleSummarize = async (transcript) => {
    setLoading(true)
    setError(null)
    setSummary(null)
    setProcessingTime(null)
    setCurrentTranscript(transcript)

    try {
      const response = await fetch('http://localhost:8000/api/summarize', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ transcript, use_rag: useRAG }),
      })

      const data = await response.json()

      if (data.success) {
        setSummary(data.summary)
        setProcessingTime(data.processing_time_ms)
      } else {
        setError(data.error || 'Failed to generate summary')
      }
    } catch (err) {
      setError(`Network error: ${err.message}`)
    } finally {
      setLoading(false)
    }
  }

  const handleRegenerateSection = async (transcript, section) => {
    setLoading(true)
    setError(null)

    try {
      const response = await fetch('http://localhost:8000/api/summarize/regenerate-section', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ transcript, section, use_rag: useRAG }),
      })

      if (!response.ok) {
        throw new Error('Failed to regenerate section')
      }

      const data = await response.json()
      
      // Update the specific section in the summary
      // Map backend section names to frontend summary keys
      const sectionKeyMap = {
        'topics': 'topics',
        'decisions_made': 'decisions_made',
        'deferred_items': 'deferred_items',
        'action_items': 'action_items'
      }
      const summaryKey = sectionKeyMap[section] || section
      
      setSummary((prev) => ({
        ...prev,
        [summaryKey]: data.data,
      }))
    } catch (err) {
      setError(`Error regenerating section: ${err.message}`)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>Smart Meeting Summary Generator</h1>
        <p className="subtitle">AI-powered meeting transcript analysis with hallucination control</p>
      </header>

      <main className="app-main">
        <MeetingInput 
          onSummarize={handleSummarize} 
          loading={loading}
          useRAG={useRAG}
          onRAGToggle={setUseRAG}
        />

        {error && (
          <div className="error-message">
            <strong>Error:</strong> {error}
          </div>
        )}

        {processingTime && (
          <div className="processing-info">
            Processed in {processingTime.toFixed(0)}ms
          </div>
        )}

        {summary && (
          <SummaryDisplay 
            summary={summary}
            transcript={currentTranscript}
            onRegenerateSection={handleRegenerateSection}
          />
        )}
      </main>

      <footer className="app-footer">
        <p>Built for Entrata India - Data & Analytics Software Engineer Assessment</p>
      </footer>
    </div>
  )
}

export default App

