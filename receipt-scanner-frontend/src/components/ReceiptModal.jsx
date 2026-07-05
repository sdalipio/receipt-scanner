import { useEffect, useState } from 'react'
import { X } from 'lucide-react'
import { fetchReceiptImage } from '../services/api'

export default function ReceiptModal({ expenseId, title, onClose }) {
  const [src, setSrc] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let url
    fetchReceiptImage(expenseId)
      .then((objectUrl) => { url = objectUrl; setSrc(objectUrl) })
      .catch(() => setError('Could not load the receipt image.'))
    const onKey = (e) => e.key === 'Escape' && onClose()
    window.addEventListener('keydown', onKey)
    return () => {
      window.removeEventListener('keydown', onKey)
      if (url) URL.revokeObjectURL(url) // free the blob memory
    }
  }, [expenseId, onClose])

  return (
    <div className="modal-backdrop" onClick={onClose} role="presentation">
      <div
        className="modal"
        role="dialog"
        aria-modal="true"
        aria-label={`Receipt image — ${title}`}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="modal-head">
          <span>{title}</span>
          <button className="modal-close" onClick={onClose} aria-label="Close" autoFocus>
            <X size={18} />
          </button>
        </div>
        {error && <div className="error" role="alert">{error}</div>}
        {!src && !error && <div className="scanning"><span className="spin" /> Loading…</div>}
        {src && <img className="modal-img" src={src} alt={`Original receipt from ${title}`} />}
      </div>
    </div>
  )
}
