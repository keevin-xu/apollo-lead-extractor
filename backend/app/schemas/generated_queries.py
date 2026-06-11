from datetime import datetime

from app.schemas.common import ORMModel


class GeneratedQueryRead(ORMModel):
    id: int
    job_id: str
    titles_json: list[str]
    keywords_json: list[str]
    industries_json: list[str]
    exclude_titles_json: list[str]
    raw_ai_output: str | None
    created_at: datetime
