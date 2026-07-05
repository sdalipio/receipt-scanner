import { Link, Navigate } from 'react-router-dom'
import { ScanLine, Sparkles, BarChart3, Camera } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

const FEATURES = [
  {
    icon: Camera,
    title: 'Snap & forget',
    text: 'Photograph any receipt — the vision AI reads merchants, items, and totals for you. No typing.',
  },
  {
    icon: Sparkles,
    title: 'AI that explains',
    text: 'One click gets plain-English insights: your biggest categories, trends, and outliers.',
  },
  {
    icon: BarChart3,
    title: 'Real analytics',
    text: 'Spending over time, category breakdowns, and top merchants — updated with every scan.',
  },
]

export default function LandingPage() {
  const { session } = useAuth()
  if (session) return <Navigate to="/app" replace />

  return (
    <div className="landing">
      <header className="landing-nav">
        <div className="brand">
          <span className="logo"><ScanLine size={20} /></span>
          Receipt Scanner
        </div>
        <nav>
          <Link className="nav-link" to="/login">Log in</Link>
          <Link className="btn-cta small" to="/register">Get started</Link>
        </nav>
      </header>

      <section className="hero">
        <h1>Your receipts, <span className="accent">read by AI.</span></h1>
        <p>
          Stop typing expenses by hand. Snap a photo — Receipt Scanner extracts
          every detail, categorizes it, and turns your spending into insights.
        </p>
        <div className="hero-actions">
          <Link className="btn-cta" to="/register">Start scanning — it's free</Link>
          <Link className="btn-ghost" to="/login">I have an account</Link>
        </div>
      </section>

      <section className="features" aria-label="Features">
        {FEATURES.map(({ icon: Icon, title, text }) => (
          <article className="feature" key={title}>
            <div className="feature-icon"><Icon size={20} /></div>
            <h3>{title}</h3>
            <p>{text}</p>
          </article>
        ))}
      </section>

      <footer className="landing-foot">
        Built with FastAPI, React, and Groq vision AI.
      </footer>
    </div>
  )
}
