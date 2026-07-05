import { useState } from 'react'
import { Sparkles } from 'lucide-react'
import { generateInsights } from '../services/api'

export default function InsightsPanel() {
  const [insights, setInsights] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const run = async () => {
    setLoading(true)
    setError('')
    try {
      const res = await generateInsights()
      setInsights(res.insights)
    } catch (e) {
      setError(e.message || 'Could not generate insights.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="insights">
      <div className="insights-head">
        <div className="insights-title">
          <Sparkles size={16} aria-hidden="true" /> AI Insights
        </div>
        <button
          className="btn-insights"
          onClick={run}
          disabled={loading}
          aria-busy={loading}
        >
          {loading ? <span className="spin" aria-hidden="true" /> : null}
          {loading ? 'Analyzing…' : insights ? 'Refresh' : 'Generate insights'}
        </button>
      </div>

      {error && <div className="error" role="alert">{error}</div>}

      {insights && !error && (
        <ul className="insights-list">
          {insights.map((line, i) => (
            <li key={i}>{line}</li>
          ))}
        </ul>
      )}

      {!insights && !error && !loading && (
        <p className="insights-hint">
          Let AI analyze your spending — trends, top categories, and outliers in plain English.
        </p>
      )}
    </div>
  )
}
