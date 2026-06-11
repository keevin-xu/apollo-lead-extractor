# Data Model Draft

## Tables

- `users`
- `search_jobs`
- `generated_queries`
- `raw_candidates`
- `leads`
- `exports`

## Lead Output

```text
Name
Title
Company
Company domain
Location
LinkedIn URL
Work email
Email status
Source
```

## CSV Export Schema

Endpoint:

```http
GET /api/search-jobs/{job_id}/export.csv
```

The CSV export includes one row per final cleaned lead from the `leads` table.

Column order:

| Column | Source field | Description |
| --- | --- | --- |
| Name | `leads.name` | Person's full name from Apollo enrichment/search data. |
| Title | `leads.title` | Current professional title. |
| Company | `leads.company` | Current employer name. |
| Company domain | `leads.company_domain` | Current employer domain, normalized without protocol or `www.`. |
| Location | `leads.location` | Person location when Apollo provides it. |
| LinkedIn URL | `leads.linkedin_url` | LinkedIn/profile URL from Apollo. |
| Work email | `leads.email` | Final retained email address after filtering and deduplication. |
| Email status | `leads.email_status` | Apollo email status, such as `verified` or `likely to engage`. |
| Source | `leads.source` | Lead data source. For v1 this is `apollo`. |

Export rules:

```text
Only final cleaned leads are exported.
Raw candidates are not exported.
Rejected/generic/personal emails are not exported.
Internal IDs, raw Apollo JSON, and search job metadata are not exported.
Column names and order should remain stable for v1.
```

Example:

```csv
Name,Title,Company,Company domain,Location,LinkedIn URL,Work email,Email status,Source
Jane Doe,Senior Platform Engineer,Acme Cloud,acmecloud.com,Austin TX,https://linkedin.com/in/janedoe,jane@acmecloud.com,verified,apollo
```
