export default function CategorySummary({ summary }) {
  if (!summary.length) return null
  const max = Math.max(...summary.map((s) => s.total), 1)

  return (
    <div className="cats">
      {summary.map((s) => (
        <div className="cat-row" key={s.category || 'Other'}>
          <div className="cat-head">
            <span className="name">{s.category || 'Other'}</span>
            <span className="amt">
              {s.count} receipt{s.count === 1 ? '' : 's'} ·{' '}
              {Number(s.total).toLocaleString(undefined, { minimumFractionDigits: 2 })}
            </span>
          </div>
          <div className="bar"><span style={{ width: `${(s.total / max) * 100}%` }} /></div>
        </div>
      ))}
    </div>
  )
}
