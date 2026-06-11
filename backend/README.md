# Backend

FastAPI service for search jobs, query expansion, Apollo API calls, filtering, deduplication, persistence, and CSV exports.

## Planned Modules

- `app/api`: HTTP routes
- `app/core`: settings and app configuration
- `app/db`: database session and migrations
- `app/models`: ORM models
- `app/schemas`: request and response schemas
- `app/services`: pipeline integrations and business logic
- `app/workers`: background job entrypoints

## Local Setup

Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Run the API:

```bash
PYTHONPATH=. uvicorn app.main:app --reload
```

Initialize database tables:

```bash
PYTHONPATH=. python scripts/init_db.py
```

Run tests:

```bash
PYTHONPATH=. pytest -q
```

Run these commands from the `backend/` directory. The settings loader can read either `backend/.env` or the repo-root `.env`.

The MVP uses SQLAlchemy `create_all` for setup. Replace this with Alembic migrations before production schema changes become frequent.

## Required Environment

```env
DATABASE_URL=postgresql://...
APP_ENV=development
OPENAI_API_KEY=...
OPENAI_QUERY_MODEL=gpt-5.5
APOLLO_API_KEY=...
MAX_TITLES_PER_JOB=10
MAX_KEYWORDS_PER_JOB=20
MAX_CANDIDATES_PER_JOB=25
MAX_ENRICHMENTS_PER_JOB=10
```

Optional for later:

```env
EMAIL_VERIFIER_API_KEY=
REDIS_URL=
```

For local-only development without Postgres:

```env
DATABASE_URL=sqlite:///./apollo_searcher.db
```

## API Routes

```http
POST /api/search-jobs
GET /api/search-jobs/{job_id}
GET /api/search-jobs/{job_id}/leads
GET /api/search-jobs/{job_id}/export.csv
```

`POST /api/search-jobs` creates a queued job record. The pipeline runner can then process that job through query generation, Apollo search, enrichment, filtering, deduplication, and completion.

## Pipeline

The pipeline function is:

```python
run_search_pipeline(db, job_id)
```

Status flow:

```text
queued
generating_queries
searching
enriching
completed
```

On failure:

```text
failed
```

The automated tests pass fake OpenAI and Apollo services into the pipeline, so tests do not spend API credits.

## Background Jobs

Without `REDIS_URL`, `POST /api/search-jobs` runs the pipeline with FastAPI `BackgroundTasks`.

With `REDIS_URL`, `POST /api/search-jobs` enqueues the job to Celery. Run the worker separately:

```bash
PYTHONPATH=. celery -A app.workers.celery_app.celery_app worker --loglevel=info
```

Render background worker settings:

```text
Root directory: backend
Build command: python3 -m pip install -r requirements.txt
Start command: PYTHONPATH=. celery -A app.workers.celery_app.celery_app worker --loglevel=info
```

The worker needs the same env vars as the API service, plus `REDIS_URL`.

## Controlled Live Smoke Test

Before a real run, lower caps:

```env
MAX_CANDIDATES_PER_JOB=3
MAX_ENRICHMENTS_PER_JOB=1
```

Then run one narrow job only. This will call:

```text
OpenAI Responses API
Apollo People Search
Apollo People Enrichment
```

Do not run broad searches until the small smoke test succeeds.
