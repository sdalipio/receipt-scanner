import { useRef, useState } from 'react'
import { ScanLine, Camera } from 'lucide-react'

export default function UploadCard({ onFile, scanning }) {
  const inputRef = useRef(null)
  const [drag, setDrag] = useState(false)

  const pick = (files) => {
    if (files && files[0]) onFile(files[0])
  }

  if (scanning) {
    return (
      <div className="upload">
        <div className="scanning">
          <span className="spin" /> Reading your receipt with AI…
        </div>
      </div>
    )
  }

  return (
    <div
      className={'upload' + (drag ? ' drag' : '')}
      onClick={() => inputRef.current?.click()}
      onDragOver={(e) => { e.preventDefault(); setDrag(true) }}
      onDragLeave={() => setDrag(false)}
      onDrop={(e) => { e.preventDefault(); setDrag(false); pick(e.dataTransfer.files) }}
    >
      <div className="icon"><ScanLine size={34} /></div>
      <h3>Scan a receipt</h3>
      <p>Drag &amp; drop a photo, or click to choose one</p>
      <p style={{ marginTop: 8, display: 'inline-flex', gap: 6, alignItems: 'center' }}>
        <Camera size={14} /> On mobile this opens your camera
      </p>
      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        capture="environment"
        onChange={(e) => pick(e.target.files)}
      />
    </div>
  )
}
