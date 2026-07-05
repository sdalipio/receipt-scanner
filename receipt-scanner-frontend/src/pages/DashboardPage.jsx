import { useEffect, useState } from 'react'
import { ScanLine, LogOut } from 'lucide-react'

import UploadCard from '../components/UploadCard'
import ExpenseList from '../components/ExpenseList'
import CategorySummary from '../components/CategorySummary'
import TrendChart from '../components/TrendChart'
import TopMerchants from '../components/TopMerchants'
import InsightsPanel from '../components/InsightsPanel'
import ReceiptModal from '../components/ReceiptModal'
import { useAuth } from '../context/AuthContext'
import {
  scanReceipt, getExpenses, getSummary, deleteExpense, checkHealth, getAnalytics,
} from '../services/api'

export default function DashboardPage() {
  const { session, logout } = useAuth()
  const [expenses, setExpenses] = useState([])
  const [summary, setSummary] = useState([])
  const [analytics, setAnalytics] = useState(null)
  const [scanning, setScanning] = useState(false)
  const [error, setError] = useState('')
  const [health, setHealth] = useState({ status: '...', groq_configured: true })
  const [viewing, setViewing] = useState(null) // {id, title} for the receipt modal

  const refresh = async () => {
    try {
      const [ex, sm, an] = await Promise.all([getExpenses(), getSummary(), getAnalytics()])
      setExpenses(ex)
      setSummary(sm)
      setAnalytics(an)
    } catch {
      /* 401 handled globally by AuthContext */
    }
  }

  useEffect(() => {
    checkHealth().then(setHealth)
    refresh()
  }, [])

  const handleFile = async (file) => {
    setError('')
    setScanning(true)
    try {
      await scanReceipt(file)
      await refresh()
    } catch (e) {
      setError(e.message || 'Something went wrong scanning the receipt.')
    } finally {
      setScanning(false)
    }
  }

  const handleDelete = async (id) => {
    await deleteExpense(id)
    refresh()
  }

  const grandTotal = expenses.reduce((sum, e) => sum + (e.total || 0), 0)
  const online = health.status === 'ok'

  return (
    <div className="shell">
      <div className="header">
        <div className="title">
          <div className="logo"><ScanLine size={22} /></div>
          <div><h1>Receipt Scanner</h1></div>
        </div>
        <div className="header-right">
          <span className="badge">
            <span className={'dot' + (online ? '' : ' down')} />
            {online ? 'AI online' : 'Backend offline'}
          </span>
          <span className="user-email">{session?.email}</span>
          <button className="btn-logout" onClick={logout} title="Log out">
            <LogOut size={15} /> Logout
          </button>
        </div>
      </div>
      <p className="sub">Snap a receipt — AI reads it and tracks your spending automatically.</p>

      <div className="kpis">
        <div className="kpi">
          <div className="label">Total tracked</div>
          <div className="value">{grandTotal.toLocaleString(undefined, { minimumFractionDigits: 2 })}</div>
        </div>
        <div className="kpi">
          <div className="label">Receipts</div>
          <div className="value">{expenses.length}</div>
        </div>
        <div className="kpi">
          <div className="label">Avg receipt</div>
          <div className="value">
            {(analytics?.overview?.avg_receipt || 0).toLocaleString(undefined, { minimumFractionDigits: 2 })}
          </div>
        </div>
      </div>

      <UploadCard onFile={handleFile} scanning={scanning} />

      {error && <div className="error" role="alert">{error}</div>}
      {!online && (
        <div className="info">
          The backend isn’t reachable. Start it with{' '}
          <code>uvicorn app.main:app --port 8000</code> in <code>receipt-scanner-api</code>.
        </div>
      )}

      {expenses.length > 0 && (
        <>
          <div className="section-title">AI insights</div>
          <InsightsPanel />
        </>
      )}

      {analytics?.monthly_trend?.length > 0 && (
        <>
          <div className="section-title">Spending over time</div>
          <TrendChart trend={analytics.monthly_trend} />
        </>
      )}

      {summary.length > 0 && (
        <>
          <div className="section-title">Spending by category</div>
          <CategorySummary summary={summary} />
        </>
      )}

      {analytics?.top_merchants?.length > 1 && (
        <>
          <div className="section-title">Top merchants</div>
          <TopMerchants merchants={analytics.top_merchants} />
        </>
      )}

      <div className="section-title">Recent receipts</div>
      <ExpenseList
        expenses={expenses}
        onDelete={handleDelete}
        onView={(e) => setViewing({ id: e.id, title: e.merchant || 'Receipt' })}
      />

      {viewing && (
        <ReceiptModal
          expenseId={viewing.id}
          title={viewing.title}
          onClose={() => setViewing(null)}
        />
      )}
    </div>
  )
}
