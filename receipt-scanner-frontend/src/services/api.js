// Talks to the Receipt Scanner FastAPI backend.
// Attaches the JWT from localStorage; a 401 triggers the auth-failure handler
// (set by AuthContext) so expired sessions log out cleanly.

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const STORAGE_KEY = 'receipt-scanner-auth'

let onAuthFailure = null
export function setAuthFailureHandler(fn) {
  onAuthFailure = fn
}

function authHeaders() {
  try {
    const session = JSON.parse(localStorage.getItem(STORAGE_KEY))
    return session?.token ? { Authorization: `Bearer ${session.token}` } : {}
  } catch {
    return {}
  }
}

async function request(path, options = {}) {
  const res = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: { ...authHeaders(), ...(options.headers || {}) },
  })
  if (res.status === 401 && onAuthFailure) onAuthFailure()
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail || `Request failed (${res.status})`)
  }
  return res
}

// ── Auth ─────────────────────────────────────────────────────────

export async function apiRegister(email, password) {
  const res = await fetch(`${API_URL}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  })
  const body = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(body.detail || 'Registration failed.')
  return body
}

export async function apiLogin(email, password) {
  const res = await fetch(`${API_URL}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  })
  const body = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(body.detail || 'Login failed.')
  return body
}

// ── Expenses ─────────────────────────────────────────────────────

export async function scanReceipt(file) {
  const form = new FormData()
  form.append('file', file)
  const res = await request('/scan', { method: 'POST', body: form })
  return res.json()
}

export async function getExpenses() {
  return (await request('/expenses')).json()
}

export async function getSummary() {
  return (await request('/summary')).json()
}

export async function getAnalytics() {
  return (await request('/analytics')).json()
}

export async function generateInsights() {
  return (await request('/insights', { method: 'POST' })).json()
}

export async function deleteExpense(id) {
  await request(`/expenses/${id}`, { method: 'DELETE' })
}

export async function fetchReceiptImage(id) {
  const res = await request(`/expenses/${id}/image`)
  return URL.createObjectURL(await res.blob())
}

export async function checkHealth() {
  try {
    const res = await fetch(`${API_URL}/health`)
    return await res.json()
  } catch {
    return { status: 'down', groq_configured: false }
  }
}
