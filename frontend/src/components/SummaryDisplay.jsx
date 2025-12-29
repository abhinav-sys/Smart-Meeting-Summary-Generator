import React, { useState } from 'react'
import './SummaryDisplay.css'

function SummaryDisplay({ summary, transcript: initialTranscript, onRegenerateSection }) {
  const [editingSection, setEditingSection] = useState(null)
  const [transcript, setTranscript] = useState(initialTranscript || '')

  const handleRegenerate = (section) => {
    const transcriptToUse = transcript.trim() || initialTranscript
    if (transcriptToUse) {
      // Map frontend section names to backend API section names
      const sectionMap = {
        'decisions': 'decisions_made',
        'deferred': 'deferred_items'
      }
      const apiSection = sectionMap[section] || section
      onRegenerateSection(transcriptToUse, apiSection)
      setEditingSection(null)
      setTranscript(initialTranscript) // Reset to original
    }
  }

  return (
    <div className="summary-display">
      <h2>Meeting Summary</h2>

      {/* Executive Summary Section - NEW */}
      {summary.executive_summary && summary.executive_summary.length > 0 && (
        <section className="summary-section executive-summary-section">
          <h3>Meeting Outcome Summary</h3>
          <ul className="executive-summary-list">
            {summary.executive_summary.map((bullet, idx) => (
              <li key={idx} className="executive-bullet">{bullet}</li>
            ))}
          </ul>
        </section>
      )}

      {/* Topics Section - Updated with subtopics */}
      <section className="summary-section">
        <div className="section-header">
          <h3>Main Topics</h3>
          <button
            className="regenerate-btn"
            onClick={() => setEditingSection(editingSection === 'topics' ? null : 'topics')}
          >
            {editingSection === 'topics' ? 'Cancel' : 'Regenerate'}
          </button>
        </div>
        
        {editingSection === 'topics' && (
          <div className="regenerate-panel">
            <textarea
              placeholder="Edit transcript if needed, or use original..."
              rows={4}
              value={transcript}
              onChange={(e) => setTranscript(e.target.value)}
            />
            <button onClick={() => handleRegenerate('topics')}>Regenerate Topics</button>
          </div>
        )}

        {summary.topics && summary.topics.length > 0 ? (
          <div className="topics-list">
            {summary.topics.map((topic, idx) => (
              <div key={idx} className="topic-item">
                <div className="topic-name">{typeof topic === 'string' ? topic : topic.topic}</div>
                {topic.subtopics && topic.subtopics.length > 0 && (
                  <ul className="subtopics-list">
                    {topic.subtopics.map((subtopic, subIdx) => (
                      <li key={subIdx} className="subtopic-item">{subtopic}</li>
                    ))}
                  </ul>
                )}
                {topic.evidence && (
                  <div className="topic-evidence">"{topic.evidence}"</div>
                )}
              </div>
            ))}
          </div>
        ) : (
          <p className="no-data">No topics identified</p>
        )}
      </section>

      {/* Decisions Made Section - Renamed from Key Decisions */}
      <section className="summary-section">
        <div className="section-header">
          <h3>Decisions & Deferrals</h3>
          <button
            className="regenerate-btn"
            onClick={() => setEditingSection(editingSection === 'decisions' ? null : 'decisions')}
          >
            {editingSection === 'decisions' ? 'Cancel' : 'Regenerate'}
          </button>
        </div>

        {editingSection === 'decisions' && (
          <div className="regenerate-panel">
            <textarea
              placeholder="Edit transcript if needed, or use original..."
              rows={4}
              value={transcript}
              onChange={(e) => setTranscript(e.target.value)}
            />
            <button onClick={() => handleRegenerate('decisions')}>Regenerate Decisions</button>
          </div>
        )}

        {/* Decisions Made */}
        <div className="decisions-subsection">
          <h4>Decisions Made</h4>
          {summary.decisions_made && summary.decisions_made.length > 0 ? (
            <div className="decisions-list">
              {summary.decisions_made.map((decision, idx) => (
                <div key={idx} className="decision-item">
                  <div className="decision-header">
                    <div className="decision-text">{decision.decision}</div>
                    {decision.confidence && (
                      <span className={`confidence-badge confidence-${decision.confidence}`}>
                        {decision.confidence}
                      </span>
                    )}
                  </div>
                  {decision.evidence && (
                    <div className="decision-evidence">
                      <strong>Evidence:</strong> "{decision.evidence}"
                      {decision.extraction_rule && (
                        <div className="extraction-rule">
                          <strong>Why extracted:</strong> {decision.extraction_rule}
                        </div>
                      )}
                    </div>
                  )}
                  {decision.context && (
                    <div className="decision-context">{decision.context}</div>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <p className="no-data">No explicit decisions confirmed in the transcript</p>
          )}
        </div>

        {/* Deferred Items - NEW */}
        <div className="deferred-subsection">
          <h4>Deferred / No Decision Taken</h4>
          {summary.deferred_items && summary.deferred_items.length > 0 ? (
            <div className="deferred-list">
              {summary.deferred_items.map((item, idx) => (
                <div key={idx} className="deferred-item">
                  <div className="deferred-text">{item.item}</div>
                  {item.evidence && (
                    <div className="deferred-evidence">
                      <strong>Evidence:</strong> "{item.evidence}"
                    </div>
                  )}
                  {item.reason && (
                    <div className="deferred-reason">
                      <strong>Reason:</strong> {item.reason}
                    </div>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <p className="no-data">No deferred items identified</p>
          )}
        </div>
      </section>

      {/* Action Items Section - Updated with mandatory owner */}
      <section className="summary-section">
        <div className="section-header">
          <h3>Action Items</h3>
          <button
            className="regenerate-btn"
            onClick={() => setEditingSection(editingSection === 'action_items' ? null : 'action_items')}
          >
            {editingSection === 'action_items' ? 'Cancel' : 'Regenerate'}
          </button>
        </div>

        {editingSection === 'action_items' && (
          <div className="regenerate-panel">
            <textarea
              placeholder="Edit transcript if needed, or use original..."
              rows={4}
              value={transcript}
              onChange={(e) => setTranscript(e.target.value)}
            />
            <button onClick={() => handleRegenerate('action_items')}>Regenerate Action Items</button>
          </div>
        )}

        {summary.action_items && summary.action_items.length > 0 ? (
          <div className="action-items-list">
            {summary.action_items.map((item, idx) => (
              <div key={idx} className="action-item">
                <div className="action-header">
                  <div className="action-description">{item.description}</div>
                  {item.confidence && (
                    <span className={`confidence-badge confidence-${item.confidence}`}>
                      {item.confidence}
                    </span>
                  )}
                </div>
                {item.evidence && (
                  <div className="action-evidence">
                    <strong>Evidence:</strong> "{item.evidence}"
                    {item.extraction_rule && (
                      <div className="extraction-rule">
                        <strong>Why extracted:</strong> {item.extraction_rule}
                      </div>
                    )}
                  </div>
                )}
                <div className="action-meta">
                  {item.owner && (
                    <span className="action-owner">Owner: <strong>{item.owner}</strong></span>
                  )}
                  {item.due_date && (
                    <span className="action-due">Due: {item.due_date}</span>
                  )}
                  {!item.due_date && (
                    <span className="action-due-placeholder">No due date specified</span>
                  )}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="no-data">No action items with clear owners identified</p>
        )}
      </section>

      {/* JSON Output */}
      <section className="summary-section json-section">
        <details>
          <summary className="json-summary">View Raw JSON</summary>
          <pre className="json-output">
            {JSON.stringify(summary, null, 2)}
          </pre>
        </details>
      </section>
    </div>
  )
}

export default SummaryDisplay
