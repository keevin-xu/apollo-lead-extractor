# Frontend

Next.js interface for creating search jobs, tracking progress, viewing lead tables, and exporting CSVs.

## Local Setup

Install dependencies:

```bash
npm install
```

Run the development server:

```bash
npm run dev
```

Open the URL printed by Next.js.

## Environment

```env
NEXT_PUBLIC_API_BASE_URL=/api
```

If the frontend calls FastAPI directly instead of using a proxy, set it to the backend URL:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

## Areas

- `app`: routes and pages
- `components`: reusable UI components
- `lib`: API client and utilities
- `types`: shared frontend types
