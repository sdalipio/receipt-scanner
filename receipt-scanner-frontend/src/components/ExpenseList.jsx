import { Trash2, Receipt, Image } from 'lucide-react'

function money(total, currency) {
  if (total == null) return '—'
  const cur = currency || ''
  return `${cur} ${Number(total).toLocaleString(undefined, { minimumFractionDigits: 2 })}`.trim()
}

export default function ExpenseList({ expenses, onDelete, onView }) {
  if (!expenses.length) {
    return (
      <div className="empty">
        <Receipt size={22} style={{ verticalAlign: '-4px', marginRight: 6 }} />
        No receipts yet — scan one above to get started.
      </div>
    )
  }

  return (
    <div className="exp-list">
      {expenses.map((e) => (
        <div className="exp" key={e.id}>
          <span className="cat-pill">{e.category || 'Other'}</span>
          <div className="main">
            <div className="merchant">{e.merchant || 'Unknown merchant'}</div>
            <div className="meta">
              {e.date || 'no date'} · {e.items?.length || 0} item{e.items?.length === 1 ? '' : 's'}
            </div>
          </div>
          <div className="amount">{money(e.total, e.currency)}</div>
          {e.has_image && onView && (
            <button
              className="del"
              onClick={() => onView(e)}
              title="View receipt photo"
              aria-label={`View receipt photo from ${e.merchant || 'unknown merchant'}`}
            >
              <Image size={16} />
            </button>
          )}
          <button
            className="del"
            onClick={() => onDelete(e.id)}
            title="Delete"
            aria-label={`Delete receipt from ${e.merchant || 'unknown merchant'}`}
          >
            <Trash2 size={16} />
          </button>
        </div>
      ))}
    </div>
  )
}
