import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ScanLine } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

/**
 * Shared login/register form — mode prop keeps the two pages DRY
 * while still giving each its own route and copy.
 */
export default function AuthPage({ mode }) {
  const isRegister = mode === 'register'
  const { login, register } = useAuth()
  const navigate = useNavigate()

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [pending, setPending] = useState(false)

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    if (isRegister && password.length < 8) {
      setError('Password must be at least 8 characters.')
      return
    }
    setPending(true)
    try {
      await (isRegister ? register(email, password) : login(email, password))
      navigate('/app')
    } catch (err) {
      setError(err.message)
    } finally {
      setPending(false)
    }
  }

  return (
    <div className="auth-wrap">
      <Link to="/" className="brand auth-brand">
        <span className="logo"><ScanLine size={20} /></span>
        Receipt Scanner
      </Link>

      <form className="auth-card" onSubmit={submit} noValidate>
        <h2>{isRegister ? 'Create your account' : 'Welcome back'}</h2>

        <label className="field">
          <span>Email</span>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            autoComplete="email"
            required
          />
        </label>

        <label className="field">
          <span>Password</span>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete={isRegister ? 'new-password' : 'current-password'}
            required
            minLength={isRegister ? 8 : undefined}
          />
          {isRegister && <small>At least 8 characters.</small>}
        </label>

        {error && <div className="error" role="alert">{error}</div>}

        <button className="btn-cta full" type="submit" disabled={pending} aria-busy={pending}>
          {pending ? 'Please wait…' : isRegister ? 'Create account' : 'Log in'}
        </button>

        <p className="auth-switch">
          {isRegister ? (
            <>Already have an account? <Link to="/login">Log in</Link></>
          ) : (
            <>New here? <Link to="/register">Create an account</Link></>
          )}
        </p>
      </form>
    </div>
  )
}
