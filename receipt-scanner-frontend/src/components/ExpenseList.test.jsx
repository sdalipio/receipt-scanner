import { render, screen, fireEvent } from '@testing-library/react'
import { describe, it, expect, vi } from 'vitest'
import ExpenseList from './ExpenseList'

const EXPENSES = [
  {
    id: 1,
    merchant: 'SM Supermarket',
    date: '2026-07-01',
    currency: 'PHP',
    total: 487.76,
    category: 'Groceries',
    items: [{ name: 'Milk', price: 89 }],
    has_image: true,
  },
  {
    id: 2,
    merchant: null,
    date: null,
    currency: null,
    total: null,
    category: null,
    items: [],
    has_image: false,
  },
]

describe('ExpenseList', () => {
  it('shows an empty state when there are no expenses', () => {
    render(<ExpenseList expenses={[]} onDelete={() => {}} />)
    expect(screen.getByText(/no receipts yet/i)).toBeInTheDocument()
  })

  it('renders merchant, category, and amount', () => {
    render(<ExpenseList expenses={EXPENSES} onDelete={() => {}} />)
    expect(screen.getByText('SM Supermarket')).toBeInTheDocument()
    expect(screen.getByText('Groceries')).toBeInTheDocument()
    expect(screen.getByText(/487\.76/)).toBeInTheDocument()
  })

  it('handles missing fields gracefully', () => {
    render(<ExpenseList expenses={EXPENSES} onDelete={() => {}} />)
    expect(screen.getByText('Unknown merchant')).toBeInTheDocument()
    expect(screen.getByText('—')).toBeInTheDocument() // null total
  })

  it('calls onDelete with the expense id', () => {
    const onDelete = vi.fn()
    render(<ExpenseList expenses={EXPENSES} onDelete={onDelete} />)
    fireEvent.click(screen.getByLabelText(/delete receipt from sm supermarket/i))
    expect(onDelete).toHaveBeenCalledWith(1)
  })

  it('shows the view-photo button only for expenses with images', () => {
    const onView = vi.fn()
    render(<ExpenseList expenses={EXPENSES} onDelete={() => {}} onView={onView} />)
    const viewButtons = screen.getAllByLabelText(/view receipt photo/i)
    expect(viewButtons).toHaveLength(1) // only expense #1 has an image
    fireEvent.click(viewButtons[0])
    expect(onView).toHaveBeenCalledWith(expect.objectContaining({ id: 1 }))
  })
})
