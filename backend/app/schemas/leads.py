from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import ORMModel


class RawCandidateRead(ORMModel):
    id: int
    job_id: str
    apollo_person_id: str | None
    name: str | None
    title: str | None
    company: str | None
    company_domain: str | None
    location: str | None
    linkedin_url: str | None
    created_at: datetime


class LeadRead(ORMModel):
    id: int
    job_id: str
    name: str | None
    title: str | None
    company: str | None
    company_domain: str | None
    location: str | None
    linkedin_url: str | None
    email: str | None
    email_status: str | None
    source: str
    created_at: datetime


class LeadsResponse(BaseModel):
    job_id: str
    leads: list[LeadRead]
