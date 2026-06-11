from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.models.search_job import SearchJobStatus
from app.schemas.common import ORMModel

EmailType = Literal["work", "any"]
MinimumEmailStatus = Literal["valid", "verified", "likely", "any"]


def normalize_string_list(values: list[str]) -> list[str]:
    normalized: list[str] = []
    seen: set[str] = set()

    for value in values:
        item = value.strip()
        key = item.casefold()
        if item and key not in seen:
            normalized.append(item)
            seen.add(key)

    return normalized


class SearchJobCreate(BaseModel):
    target_role: str = Field(min_length=2, max_length=255)
    location: str | None = None
    industry: list[str] = Field(default_factory=list)
    seniority: list[str] = Field(default_factory=list)
    company_size: list[str] = Field(default_factory=list)
    specialization: str | None = None
    skills_keywords: list[str] = Field(default_factory=list)
    exclude_keywords: list[str] = Field(default_factory=list)
    target_leads: int = Field(default=100, ge=1, le=1000)
    email_type: EmailType = "work"
    minimum_email_status: MinimumEmailStatus = "valid"

    @field_validator(
        "industry",
        "seniority",
        "company_size",
        "skills_keywords",
        "exclude_keywords",
        mode="after",
    )
    @classmethod
    def clean_string_lists(cls, values: list[str]) -> list[str]:
        return normalize_string_list(values)

    @field_validator("target_role", mode="after")
    @classmethod
    def clean_required_string(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be empty")
        return cleaned

    @field_validator("location", "specialization", mode="after")
    @classmethod
    def clean_optional_strings(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class SearchJobProgress(BaseModel):
    candidates_found: int = 0
    enriched: int = 0
    valid_emails: int = 0
    duplicates_removed: int = 0
    final_leads: int = 0


class SearchJobResponse(BaseModel):
    job_id: str
    status: str


class SearchJobRead(ORMModel):
    id: str
    user_id: int | None
    target_role: str
    location: str | None
    industry: list[str]
    seniority: list[str]
    company_size: list[str]
    specialization: str | None
    skills_keywords: list[str]
    exclude_keywords: list[str]
    target_leads: int
    email_type: str
    minimum_email_status: str
    status: str
    candidates_found: int
    enriched: int
    valid_emails: int
    duplicates_removed: int
    final_leads: int
    created_at: datetime
    completed_at: datetime | None
    error_message: str | None

    @property
    def job_id(self) -> str:
        return self.id

    @property
    def progress(self) -> SearchJobProgress:
        return SearchJobProgress(
            candidates_found=self.candidates_found,
            enriched=self.enriched,
            valid_emails=self.valid_emails,
            duplicates_removed=self.duplicates_removed,
            final_leads=self.final_leads,
        )


class SearchJobStatusResponse(BaseModel):
    job_id: str
    status: SearchJobStatus
    progress: SearchJobProgress = Field(default_factory=SearchJobProgress)
    error_message: str | None = None
