import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid,
} from 'recharts'

export default function TrendChart({ trend }) {
  if (!trend || trend.length === 0) return null

  if (trend.length === 1) {
    return (
      <div className="card-note">
        Spending trend unlocks once you have receipts across more than one month.
      </div>
    )
  }

  return (
    <div
      className="chart-card"
      role="img"
      aria-label={`Monthly spending chart across ${trend.length} months`}
    >
      <ResponsiveContainer width="100%" height={220}>
        <BarChart data={trend} margin={{ top: 8, right: 8, left: -12, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#eef2f7" />
          <XAxis dataKey="month" tick={{ fontSize: 12 }} stroke="#9aa3b2" />
          <YAxis tick={{ fontSize: 12 }} stroke="#9aa3b2" />
          <Tooltip
            formatter={(value) => [Number(value).toLocaleString(undefined, { minimumFractionDigits: 2 }), 'Total']}
            labelStyle={{ fontWeight: 600 }}
          />
          <Bar dataKey="total" fill="#16a34a" radius={[6, 6, 0, 0]} maxBarSize={48} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}
