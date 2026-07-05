import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, it, expect, vi } from 'vitest'

import AuthPage from './AuthPage'

// Mock the auth context so tests don't hit the real API.
const login = vi.fn()
const register = vi.fn()
vi.mock('../context/AuthContext', () => ({
  useAuth: () => ({ login, register }),
}))

// Mock navigation to observe redirects.
const navigate = vi.fn()
vi.mock('react-router-dom', async (importOriginal) => ({
  ...(await importOriginal()),
  useNavigate: () => navigate,
}))

function renderPage(mode) {
  return render(
    <MemoryRouter>
      <AuthPage mode={mode} />
    </MemoryRouter>,
  )
}

describe('AuthPage', () => {
  it('register mode rejects short passwords before calling the API', async () => {
    renderPage('register')
    fireEvent.change(screen.getByLabelText(/email/i), { target: { value: 'a@b.com' } })
    fireEvent.change(screen.getByLabelText(/password/i), { target: { value: 'short' } })
    fireEvent.click(screen.getByRole('button', { name: /create account/i }))

    expect(await screen.findByRole('alert')).toHaveTextContent(/at least 8 characters/i)
    expect(register).not.toHaveBeenCalled()
  })

  it('login mode submits credentials and navigates to /app', async () => {
    login.mockResolvedValueOnce()
    renderPage('login')
    fireEvent.change(screen.getByLabelText(/email/i), { target: { value: 'a@b.com' } })
    fireEvent.change(screen.getByLabelText(/password/i), { target: { value: 'password123' } })
    fireEvent.click(screen.getByRole('button', { name: /log in/i }))

    await waitFor(() => expect(login).toHaveBeenCalledWith('a@b.com', 'password123'))
    await waitFor(() => expect(navigate).toHaveBeenCalledWith('/app'))
  })

  it('shows the API error message when login fails', async () => {
    login.mockRejectedValueOnce(new Error('Incorrect email or password.'))
    renderPage('login')
    fireEvent.change(screen.getByLabelText(/email/i), { target: { value: 'a@b.com' } })
    fireEvent.change(screen.getByLabelText(/password/i), { target: { value: 'password123' } })
    fireEvent.click(screen.getByRole('button', { name: /log in/i }))

    expect(await screen.findByRole('alert')).toHaveTextContent(/incorrect email or password/i)
  })
})
