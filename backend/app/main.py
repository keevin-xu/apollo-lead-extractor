from fastapi import FastAPI

from app.api.routes import search_jobs

app = FastAPI(title="Apollo Searcher API")

app.include_router(search_jobs.router, prefix="/api/search-jobs", tags=["search-jobs"])


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
