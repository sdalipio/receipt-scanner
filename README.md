# Receipt Scanner — AI Expense Tracker

[![CI](https://github.com/sdalipio/receipt-scanner/actions/workflows/ci.yml/badge.svg)](https://github.com/sdalipio/receipt-scanner/actions/workflows/ci.yml)

Snap a photo of a receipt and an AI reads it, extracts the details, and tracks your
spending automatically — no manual data entry.

📷 Upload/snap receipt → 🧠 Vision AI reads it → 📊 structured expense → 💾 saved →
📈 spending tracked by category.

## What it does

1. You upload (or, on mobile, snap) a photo of a receipt.
2. A **vision-capable LLM** reads the image and extracts structured data:
   merchant, date, line items, total, currency, and a spending **category**.
3. The expense is saved and shown in a running list with **category totals**.

Built to demonstrate **vision AI** and **structured data extraction from messy
real-world images** — a step beyond text-only AI.

## Tech stack (100% free, no credit card)

| Layer | Tool |
|---|---|
| Vision AI | Groq `meta-llama/llama-4-scout-17b-16e-instruct` (free, JSON mode) |
| Backend | Python + FastAPI |
| Image handling | Pillow (downscale/compress before sending) |
| Storage | SQLite |
| Frontend | React 19 + Vite, lucide-react |

## Project structure

```
ReceiptScanner/
├── receipt-scanner-api/        # Python/FastAPI backend
│   ├── app/
│   │   ├── main.py             # /scan, /expenses, /summary, /health
│   │   ├── vision.py           # Groq vision → structured JSON
│   │   ├── db.py               # SQLite storage
│   │   ├── config.py           # settings + categories
│   │   └── schemas.py
│   └── requirements.txt
└── receipt-scanner-frontend/   # React UI
    └── src/
        ├── App.jsx
        ├── services/api.js
        └── components/         # UploadCard, ExpenseList, CategorySummary
```

## Setup & run

### Backend
```bash
cd receipt-scanner-api
pip install -r requirements.txt
cp .env.example .env        # add your FREE Groq key from console.groq.com/keys
uvicorn app.main:app --port 8000 --reload
```

### Frontend
```bash
cd receipt-scanner-frontend
npm install
npm run dev                 # http://localhost:5173
```
(Backend must be running on port 8000, or set `VITE_API_URL` in `.env`.)

## API

| Endpoint | Auth | Purpose |
|---|---|---|
| `POST /auth/register` | — | Create account → `{token, email}` |
| `POST /auth/login` | — | Log in → `{token, email}` |
| `POST /scan` | ✅ | Image upload → vision extraction → saved expense (+ stored photo) |
| `GET /expenses` | ✅ | List the current user's expenses |
| `GET /expenses/{id}/image` | ✅ | Retrieve the original receipt photo (owner only) |
| `GET /summary` | ✅ | Totals by category |
| `GET /analytics` | ✅ | Overview stats, monthly trend, categories, top merchants |
| `POST /insights` | ✅ | AI-written plain-English spending insights (on demand) |
| `DELETE /expenses/{id}` | ✅ | Remove one (deletes its stored image too) |
| `GET /health` | — | Liveness + key status |

## Authentication & accounts

- **JWT auth** — bcrypt-hashed passwords, HS256 tokens (`pyjwt`), 7-day expiry.
- **Per-user data** — every expense, analytic, and insight is scoped to the
  logged-in user; users can never see each other's receipts or images.
- Frontend: landing page → register/login → protected dashboard
  (react-router + AuthContext, token attached to every request, auto-logout on 401).

## Receipt photo storage

The compressed JPEG produced for the vision call is also saved to
`data/uploads/` and linked to the expense — click the image icon on any
receipt row to view the original photo in a modal.

## Analytics & AI insights

- **Spending over time** — monthly trend chart (recharts)
- **Top merchants** — where your money actually goes
- **AI insights** — one click asks the LLM to analyze your aggregates and write
  3-5 plain-English observations (biggest category, trends, outliers). Guarded:
  skips the LLM when there's not enough data to say anything meaningful.

Architecture note: aggregation SQL lives in `app/analytics.py` (service layer),
AI analysis in `app/insights.py` — routes in `main.py` stay thin. One module per
LLM concern (`vision.py` = extraction, `insights.py` = analysis).

## Automated testing

A full **test pyramid** guards the app — 43 automated tests across three layers:

```
        E2E (5)          Playwright — real browser, full user journeys
      Integration (19)   pytest + TestClient — API + database behavior
      Unit (19)          pytest (auth logic) & Vitest (React components)
```

| Layer | Tool | Run with |
|---|---|---|
| Backend unit + integration | pytest | `cd receipt-scanner-api && pytest -v` |
| Frontend components | Vitest + React Testing Library | `cd receipt-scanner-frontend && npm test` |
| End-to-end journeys | Playwright | `cd e2e && npm test` (add `--headed` to watch) |
| CI | GitHub Actions | runs all three on every push (`.github/workflows/ci.yml`) |

Key design points:
- **`FAKE_VISION=1` seam** — tests never call the real Groq API; extraction returns a
  deterministic fixture. Fast, free, repeatable.
- **Throwaway databases** — `RECEIPTS_DB` env points tests at temp files; real data untouched.
- Playwright's `webServer` boots both apps automatically; traces/screenshots are captured
  on failure.
- E2E coverage includes the security-critical paths: auth protection, wrong-password
  errors, and **cross-user data isolation**.

## Notes

- Handles the "no API key" case gracefully (clear message, no crash).
- Ambiguous dates (e.g. `07/04/2026`) may be read as either interpretation — the AI
  picks one; a future enhancement is inline editing of extracted fields.
- Categories: Groceries, Dining, Transport, Utilities, Shopping, Health,
  Entertainment, Other.
