# Apollo Searcher

Web app for generating Apollo lead searches from structured targeting fields, enriching profiles, filtering/deduplicating work emails, and exporting results.

## Project Layout

```text
frontend/      Next.js + Tailwind user interface
backend/       FastAPI API, pipeline services, and worker entrypoints
docs/          Product and technical notes
infra/         Deployment and infrastructure placeholders
```

## MVP Flow

```text
Search form -> search job -> AI query expansion -> Apollo search -> enrichment
-> filtering/deduplication -> saved leads -> CSV export
```

## Current State

- Frontend search form is implemented.
- Backend models, schemas, API routes, pipeline services, and CSV export are implemented.
- Tests use in-memory SQLite and fake OpenAI/Apollo services.
- External email verification is intentionally skipped for now.

## Quick Start

Create `.env` from `.env.example`, then install and run each app:

```bash
cd backend
python3 -m pip install -r requirements.txt
PYTHONPATH=. python scripts/init_db.py
PYTHONPATH=. uvicorn app.main:app --reload
```

```bash
cd frontend
npm install
npm run dev
```

Run backend tests:

```bash
cd backend
PYTHONPATH=. pytest -q
```

## Safe API Usage

Apollo enrichment can consume credits. Keep development caps low before any live run:

```env
MAX_CANDIDATES_PER_JOB=3
MAX_ENRICHMENTS_PER_JOB=1
```
