import { Store } from 'lucide-react'

export default function TopMerchants({ merchants }) {
  if (!merchants || merchants.length === 0) return null

  return (
    <div className="cats">
      {merchants.map((m, i) => (
        <div className="exp" key={m.merchant}>
          <span className="rank" aria-hidden="true">#{i + 1}</span>
          <div className="main">
            <div className="merchant">
              <Store size={14} style={{ verticalAlign: '-2px', marginRight: 6 }} />
              {m.merchant}
            </div>
            <div className="meta">{m.count} receipt{m.count === 1 ? '' : 's'}</div>
          </div>
          <div className="amount">
            {Number(m.total).toLocaleString(undefined, { minimumFractionDigits: 2 })}
          </div>
        </div>
      ))}
    </div>
  )
}
