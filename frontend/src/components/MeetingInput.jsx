import React, { useState } from 'react'
import './MeetingInput.css'

function MeetingInput({ onSummarize, loading, useRAG, onRAGToggle }) {
  const [transcript, setTranscript] = useState('')
  const [sampleLoaded, setSampleLoaded] = useState(false)

  const loadSample = () => {
    const sample = `Meeting Date: December 1, 2024
Attendees: Sarah Chen (Engineering Manager), John Doe (Product Manager), Mike Johnson (CTO)

Sarah: Good afternoon everyone. Let's start with our Q4 budget review. We have $500,000 allocated for this quarter.

John: I think we should approve this budget. We discussed this in detail last week and everyone was aligned.

Mike: I agree. Let's approve the Q4 budget of $500,000. Moving forward, we need to discuss team expansion.

Sarah: Yes, we decided we need to hire 3 more engineers. The hiring plan needs to be finalized.

John: Sarah, can you finalize the hiring plan for the engineering team? We need this by December 20th.

Sarah: Sure, I'll have it ready by then.

Mike: Great. Now let's talk about the product roadmap. We agreed to prioritize the cloud migration project for Q1 2025.

John: That's correct. We decided to proceed with the cloud migration in Q1 2025. This was discussed during our budget review.

Sarah: I'll need to review the technical requirements. Can someone send me the migration document?

Mike: I'll send it to you by end of week.

John: Perfect. One more thing - we need to schedule a follow-up meeting to discuss the implementation details.

Sarah: I'll send out calendar invites for next week.

Meeting ended at 3:30 PM.`

    setTranscript(sample)
    setSampleLoaded(true)
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    if (transcript.trim()) {
      onSummarize(transcript)
    }
  }

  return (
    <div className="meeting-input">
      <form onSubmit={handleSubmit}>
        <div className="input-header">
          <label htmlFor="transcript">Meeting Transcript / Notes</label>
          <div className="header-buttons">
            <button
              type="button"
              onClick={loadSample}
              className="sample-button"
              disabled={sampleLoaded}
            >
              {sampleLoaded ? 'Sample Loaded' : 'Load Sample'}
            </button>
            <label className="rag-toggle">
              <input
                type="checkbox"
                checked={useRAG}
                onChange={(e) => onRAGToggle(e.target.checked)}
                disabled={loading}
              />
              <span>Use RAG</span>
            </label>
          </div>
        </div>
        
        <textarea
          id="transcript"
          value={transcript}
          onChange={(e) => setTranscript(e.target.value)}
          placeholder="Paste your meeting transcript or notes here..."
          rows={12}
          required
        />
        
        <button 
          type="submit" 
          className="submit-button"
          disabled={loading || !transcript.trim()}
        >
          {loading ? 'Processing...' : 'Generate Summary'}
        </button>
      </form>
    </div>
  )
}

export default MeetingInput

