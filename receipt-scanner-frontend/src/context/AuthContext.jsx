import { createContext, useContext, useState, useCallback } from 'react'
import { apiLogin, apiRegister, setAuthFailureHandler } from '../services/api'

const AuthContext = createContext(null)

const STORAGE_KEY = 'receipt-scanner-auth'

function loadStored() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) || null
  } catch {
    return null
  }
}

export function AuthProvider({ children }) {
  const [session, setSession] = useState(loadStored)

  const persist = (next) => {
    setSession(next)
    if (next) localStorage.setItem(STORAGE_KEY, JSON.stringify(next))
    else localStorage.removeItem(STORAGE_KEY)
  }

  const login = async (email, password) => {
    const res = await apiLogin(email, password)
    persist(res)
  }

  const register = async (email, password) => {
    const res = await apiRegister(email, password)
    persist(res)
  }

  const logout = useCallback(() => persist(null), [])

  // Any 401 from the API (expired/invalid token) logs the user out.
  setAuthFailureHandler(logout)

  return (
    <AuthContext.Provider value={{ session, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside <AuthProvider>')
  return ctx
}
