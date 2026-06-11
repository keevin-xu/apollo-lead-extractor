from app.models.lead import Lead
from app.models.search_job import SearchJob

GENERIC_EMAIL_PREFIXES = {
    "admin",
    "billing",
    "careers",
    "contact",
    "hello",
    "hr",
    "info",
    "jobs",
    "marketing",
    "press",
    "recruiting",
    "sales",
    "support",
}

PERSONAL_EMAIL_DOMAINS = {
    "aol.com",
    "gmail.com",
    "hotmail.com",
    "icloud.com",
    "live.com",
    "me.com",
    "msn.com",
    "outlook.com",
    "proton.me",
    "protonmail.com",
    "yahoo.com",
}

VERIFIED_STATUSES = {"verified"}
LIKELY_STATUSES = {"likely", "likely to engage"}


def filter_leads_for_job(job: SearchJob, leads: list[Lead]) -> list[Lead]:
    return [lead for lead in leads if should_keep_lead(job, lead)]


def should_keep_lead(job: SearchJob, lead: Lead) -> bool:
    if not lead.email:
        return False

    email = lead.email.strip().lower()
    if "@" not in email:
        return False

    prefix, domain = email.split("@", 1)
    if prefix in GENERIC_EMAIL_PREFIXES:
        return False

    if job.email_type == "work" and domain in PERSONAL_EMAIL_DOMAINS:
        return False

    if job.email_type == "work" and lead.company_domain:
        company_domain = lead.company_domain.lower().removeprefix("www.")
        if domain != company_domain:
            return False

    return _meets_minimum_status(job.minimum_email_status, lead.email_status)


def _meets_minimum_status(minimum_status: str, email_status: str | None) -> bool:
    if minimum_status == "any":
        return True

    normalized = (email_status or "").strip().lower().replace("_", " ")
    if minimum_status in {"valid", "verified"}:
        return normalized in VERIFIED_STATUSES

    if minimum_status == "likely":
        return normalized in VERIFIED_STATUSES | LIKELY_STATUSES

    return False
