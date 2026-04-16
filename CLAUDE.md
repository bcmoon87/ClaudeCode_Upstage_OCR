# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Receipt Expense Tracker** — a lightweight AI-powered web app that extracts structured expense data from receipt images/PDFs using the Upstage Vision LLM (document-digitization-vision model). Users upload receipts; the app auto-parses them into structured JSON and lets users view, filter, edit, and delete expense records.

**Current repository state**: documentation and test receipt images only. The `backend/` and `frontend/` directories need to be created. API keys are already configured in `.env`.

## Planned Project Structure

```
receipt-tracker/
├── frontend/                     # React + Vite
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── UploadPage.jsx
│   │   │   └── ExpenseDetail.jsx
│   │   ├── components/
│   │   │   ├── DropZone.jsx, ParsePreview.jsx, ExpenseCard.jsx
│   │   │   ├── SummaryCard.jsx, FilterBar.jsx, Header.jsx
│   │   │   ├── Badge.jsx, Modal.jsx, Toast.jsx, ProgressBar.jsx
│   │   │   └── ReceiptImage.jsx, EditForm.jsx
│   │   └── api/
│   │       └── axios.js          # baseURL from VITE_API_BASE_URL env var
│   ├── package.json
│   └── vite.config.js
├── backend/                      # Python FastAPI
│   ├── main.py                   # App entry point with CORS and router registration
│   ├── routers/
│   │   ├── upload.py             # POST /api/upload
│   │   ├── expenses.py           # GET, DELETE, PUT /api/expenses
│   │   └── summary.py            # GET /api/summary
│   ├── services/
│   │   ├── ocr_service.py        # LangChain + Upstage Vision LLM logic
│   │   └── storage_service.py    # expenses.json read/write helpers
│   ├── data/
│   │   └── expenses.json         # Persistent store (array, append-only)
│   └── requirements.txt
├── vercel.json
├── images/                       # Test receipts (JPG/PNG/PDF) for development
└── CLAUDE.md
```

## Commands

### Backend

```bash
# Install dependencies
pip install -r backend/requirements.txt

# Run dev server (from repo root)
uvicorn backend.main:app --reload

# Swagger UI available at http://localhost:8000/docs
```

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run dev server (http://localhost:5173)
npm run dev

# Production build
npm run build
```

## Architecture

### Request flow

```
Browser (React/Vite) → HTTP REST → FastAPI → LangChain Chain
                                                    │
                                          ChatUpstage (Vision LLM)
                                                    │
                                        JSON Output Parser
                                                    │
                                          expenses.json (append)
```

### OCR pipeline (`ocr_service.py`)

1. Receive file bytes + content type
2. Preprocess: JPG/PNG → Base64; PDF → image via pdf2image → Base64
3. LangChain chain: `ChatUpstage` + `PromptTemplate` + `JsonOutputParser`
4. System prompt instructs JSON-only output matching the expense schema
5. Return parsed dict — caller appends UUID and `created_at`

### Data persistence

JSON file (`backend/data/expenses.json`) stores a flat array of expense objects. **Vercel serverless functions do not persist the file system between requests** — the MVP strategy is `localStorage` backup on the client side. For persistent storage, deploy the backend to Railway/Render, or migrate to Vercel KV / Supabase.

On Vercel, detect `os.environ.get("VERCEL") == "1"` and use `/tmp/expenses.json` as the data path.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/upload` | Upload receipt file, returns parsed expense JSON |
| `GET` | `/api/expenses` | List expenses; supports `?from=YYYY-MM-DD&to=YYYY-MM-DD` |
| `DELETE` | `/api/expenses/{id}` | Delete by UUID; 404 if not found |
| `PUT` | `/api/expenses/{id}` | Partial update by UUID |
| `GET` | `/api/summary` | Totals + category breakdown; supports `?month=YYYY-MM` |

Upload validation: accept only `image/jpeg`, `image/png`, `application/pdf`; reject files > 10 MB with HTTP 400.

## Expense Data Schema

```json
{
  "id": "uuid-v4",
  "created_at": "ISO-8601 UTC",
  "store_name": "string",
  "receipt_date": "YYYY-MM-DD",
  "receipt_time": "HH:MM | null",
  "category": "식료품 | 외식 | 교통 | 쇼핑 | 의료 | 기타",
  "items": [
    { "name": "string", "quantity": 1, "unit_price": 0, "total_price": 0 }
  ],
  "subtotal": 0,
  "discount": 0,
  "tax": 0,
  "total_amount": 0,
  "payment_method": "string | null",
  "raw_image_path": "uploads/filename"
}
```

## Environment Variables

| Variable | Used by | Description |
|----------|---------|-------------|
| `UPSTAGE_API_KEY` | Backend | Upstage API auth key |
| `VITE_API_BASE_URL` | Frontend build | Backend base URL; set to `""` for same-domain on Vercel |
| `DATA_FILE_PATH` | Backend | Override default path to `expenses.json` |

## Frontend Design Conventions

- **Colors**: Primary `indigo-600`, success `green-500`, error `red-500`, warning `amber-500`
- **Font**: Pretendard (CDN), fallback Noto Sans KR
- **Card style**: `bg-white rounded-xl border border-gray-200 shadow-sm hover:shadow-md`
- **Layout**: `max-w-4xl mx-auto px-4`, responsive grid `grid-cols-1 sm:grid-cols-2 lg:grid-cols-3`
- **Animations**: custom keyframes `slide-up`, `scale-in`, `fade-in` registered in `tailwind.config.js`
- **Toast**: `fixed bottom-4 right-4`, auto-dismiss after 3 s
- **Axios instance**: reads `VITE_API_BASE_URL`; falls back to `http://localhost:8000`

## Key Constraints

- No authentication (URL obscurity only for MVP)
- Supported receipt languages: Korean and English only
- Single-user MVP (no concurrency requirements)
- File uploads: JPG, PNG, PDF ≤ 10 MB
- Deployment: Vercel (frontend static + backend serverless via `@vercel/python` + Mangum)
- OCR target response time: ≤ 10 s (set Upstage call timeout to 15 s)

## Test Assets

Receipt images for manual/OCR testing are in `images/` (emart, starbucks, CU, Lotte, Lotteria, IKEA, Uniqlo, CGV, Megabox, medical, taxi). A GS25 PDF receipt is also available. UI error-state screenshots are in `images/ui/`.
