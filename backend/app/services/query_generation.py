import json

import httpx
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.generated_query import GeneratedQuery
from app.models.search_job import SearchJob
from app.schemas.search_jobs import normalize_string_list


class GeneratedQuerySet(BaseModel):
    titles: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    exclude_titles: list[str] = Field(default_factory=list)


class QueryGenerationResult(BaseModel):
    query_set: GeneratedQuerySet
    raw_output: str


QUERY_EXPANSION_SCHEMA = {
    "type": "object",
    "properties": {
        "titles": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Related professional titles for Apollo people search.",
        },
        "keywords": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Relevant skills, tools, and domain keywords.",
        },
        "exclude_titles": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Titles or roles that should be excluded.",
        },
    },
    "required": ["titles", "keywords", "exclude_titles"],
    "additionalProperties": False,
}


class QueryGenerationError(RuntimeError):
    pass


class QueryGenerator:
    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        self.api_key = api_key or settings.openai_api_key
        self.model = model or settings.openai_query_model

    def generate(self, job: SearchJob) -> GeneratedQuerySet:
        return self.generate_with_raw(job).query_set

    def generate_with_raw(self, job: SearchJob) -> QueryGenerationResult:
        if not self.api_key:
            if settings.app_env == "production":
                raise QueryGenerationError("OPENAI_API_KEY is required in production.")
            query_set = self._validate(self._fallback_generate(job), job)
            return QueryGenerationResult(
                query_set=query_set, raw_output=query_set.model_dump_json()
            )

        raw_output = self._call_openai(job)
        query_set = self._validate(self.parse_raw_output(raw_output), job)
        return QueryGenerationResult(query_set=query_set, raw_output=raw_output)

    def generate_and_save(self, db: Session, job: SearchJob) -> GeneratedQuery:
        result = self.generate_with_raw(job)
        query_set = result.query_set

        generated_query = GeneratedQuery(
            job_id=job.id,
            titles_json=query_set.titles,
            keywords_json=query_set.keywords,
            industries_json=job.industry,
            exclude_titles_json=query_set.exclude_titles,
            raw_ai_output=result.raw_output,
        )
        db.add(generated_query)
        db.commit()
        db.refresh(generated_query)
        return generated_query

    def parse_raw_output(self, raw_output: str) -> GeneratedQuerySet:
        try:
            parsed = GeneratedQuerySet.model_validate_json(raw_output)
        except ValidationError as exc:
            raise QueryGenerationError("OpenAI returned invalid query JSON.") from exc

        return self._clean(parsed)

    def _call_openai(self, job: SearchJob) -> str:
        response = httpx.post(
            "https://api.openai.com/v1/responses",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "input": [
                    {
                        "role": "system",
                        "content": (
                            "You expand lead-search targeting into Apollo-ready "
                            "professional titles, skills, keywords, and exclusions. "
                            "Return only the requested structured JSON."
                        ),
                    },
                    {
                        "role": "user",
                        "content": self._build_prompt(job),
                    },
                ],
                "text": {
                    "format": {
                        "type": "json_schema",
                        "name": "apollo_query_expansion",
                        "schema": QUERY_EXPANSION_SCHEMA,
                        "strict": True,
                    }
                },
            },
            timeout=45,
        )

        try:
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise QueryGenerationError(
                f"OpenAI query generation failed: {response.text}"
            ) from exc

        return self._extract_output_text(response.json())

    def _extract_output_text(self, response_json: dict) -> str:
        if isinstance(response_json.get("output_text"), str):
            return response_json["output_text"]

        for output_item in response_json.get("output", []):
            for content_item in output_item.get("content", []):
                text = content_item.get("text")
                if isinstance(text, str):
                    return text

        raise QueryGenerationError("OpenAI response did not contain text output.")

    def _build_prompt(self, job: SearchJob) -> str:
        return json.dumps(
            {
                "target_role": job.target_role,
                "location": job.location,
                "industry": job.industry,
                "seniority": job.seniority,
                "company_size": job.company_size,
                "specialization": job.specialization,
                "skills_keywords": job.skills_keywords,
                "exclude_keywords": job.exclude_keywords,
                "target_leads": job.target_leads,
                "email_type": job.email_type,
                "minimum_email_status": job.minimum_email_status,
                "instructions": {
                    "max_titles": settings.max_titles_per_job,
                    "max_keywords": settings.max_keywords_per_job,
                    "include_user_keywords": True,
                    "include_user_exclusions": True,
                    "avoid_unrelated_roles": True,
                },
            },
            indent=2,
        )

    def _fallback_generate(self, job: SearchJob) -> GeneratedQuerySet:
        titles = [
            job.target_role,
            f"{job.target_role} Engineer",
            f"Senior {job.target_role}",
        ]
        keywords = [*job.skills_keywords, *(job.industry or [])]
        exclude_titles = job.exclude_keywords
        return self._clean(
            GeneratedQuerySet(
                titles=titles, keywords=keywords, exclude_titles=exclude_titles
            )
        )

    def _clean(self, query_set: GeneratedQuerySet) -> GeneratedQuerySet:
        titles = normalize_string_list(query_set.titles)[: settings.max_titles_per_job]
        keywords = normalize_string_list(query_set.keywords)[
            : settings.max_keywords_per_job
        ]
        exclude_titles = normalize_string_list(query_set.exclude_titles)

        return GeneratedQuerySet(
            titles=titles,
            keywords=keywords,
            exclude_titles=exclude_titles,
        )

    def _validate(self, query_set: GeneratedQuerySet, job: SearchJob) -> GeneratedQuerySet:
        from app.services.query_validation import validate_generated_query

        return validate_generated_query(query_set, job)
