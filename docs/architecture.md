# Architecture

## Recommended MVP

```text
Next.js frontend
FastAPI backend
PostgreSQL database
Apollo API
AI API for query expansion
CSV export
```

Redis and Celery can be added after the first version needs durable background jobs.

## Pipeline Stages

1. User submits structured targeting fields.
2. Backend creates a search job.
3. AI generates related titles, keywords, and exclusions.
4. Backend validates and caps generated filters.
5. Apollo People Search returns raw candidates.
6. Apollo enrichment retrieves work emails.
7. Email verifier checks deliverability.
8. Backend deduplicates leads.
9. Final leads are saved.
10. User views and exports results.
