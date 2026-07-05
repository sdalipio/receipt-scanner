import { render, screen } from '@testing-library/react'
import { describe, it, expect } from 'vitest'
import CategorySummary from './CategorySummary'

describe('CategorySummary', () => {
  it('renders nothing when summary is empty', () => {
    const { container } = render(<CategorySummary summary={[]} />)
    expect(container).toBeEmptyDOMElement()
  })

  it('renders each category with count and total', () => {
    render(
      <CategorySummary
        summary={[
          { category: 'Groceries', count: 3, total: 600 },
          { category: 'Dining', count: 1, total: 385 },
        ]}
      />,
    )
    expect(screen.getByText('Groceries')).toBeInTheDocument()
    expect(screen.getByText(/3 receipts/)).toBeInTheDocument()
    expect(screen.getByText('Dining')).toBeInTheDocument()
    expect(screen.getByText(/1 receipt ·/)).toBeInTheDocument() // singular form
  })

  it('labels a null category as Other', () => {
    render(<CategorySummary summary={[{ category: null, count: 1, total: 10 }]} />)
    expect(screen.getByText('Other')).toBeInTheDocument()
  })
})
