# API

## Create Search Job

```http
POST /api/search-jobs
```

Returns:

```json
{
  "job_id": "search_123",
  "status": "queued"
}
```

## Get Search Job

```http
GET /api/search-jobs/{job_id}
```

Returns:

```json
{
  "job_id": "search_123",
  "status": "completed",
  "progress": {
    "candidates_found": 2,
    "enriched": 2,
    "valid_emails": 1,
    "duplicates_removed": 0,
    "final_leads": 1
  },
  "error_message": null
}
```

## Get Leads

```http
GET /api/search-jobs/{job_id}/leads
```

Returns:

```json
{
  "job_id": "search_123",
  "leads": [
    {
      "id": 1,
      "job_id": "search_123",
      "name": "Jane Doe",
      "title": "Platform Engineer",
      "company": "Acme Cloud",
      "company_domain": "acmecloud.com",
      "location": "Austin, TX",
      "linkedin_url": "https://linkedin.com/in/janedoe",
      "email": "jane@acmecloud.com",
      "email_status": "verified",
      "source": "apollo",
      "created_at": "2026-06-11T00:00:00"
    }
  ]
}
```

## Export CSV

```http
GET /api/search-jobs/{job_id}/export.csv
```

Returns a CSV download with the stable v1 columns documented in `docs/schema.md`.
