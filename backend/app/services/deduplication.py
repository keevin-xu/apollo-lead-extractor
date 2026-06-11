from app.models.lead import Lead


def deduplicate_leads(leads: list[dict]) -> list[dict]:
    seen: set[str] = set()
    deduped: list[dict] = []

    for lead in leads:
        key = lead.get("email") or lead.get("linkedin_url") or lead.get("apollo_person_id")
        if not key or key in seen:
            continue
        seen.add(key)
        deduped.append(lead)

    return deduped


def deduplicate_lead_models(leads: list[Lead]) -> tuple[list[Lead], int]:
    seen: set[str] = set()
    deduped: list[Lead] = []
    duplicates_removed = 0

    for lead in leads:
        key = _dedupe_key(lead)
        if not key or key in seen:
            duplicates_removed += 1
            continue
        seen.add(key)
        deduped.append(lead)

    return deduped, duplicates_removed


def _dedupe_key(lead: Lead) -> str | None:
    for value in (lead.apollo_person_id, lead.email, lead.linkedin_url):
        if value:
            return value.strip().casefold()

    if lead.name and lead.company:
        return f"{lead.name.strip().casefold()}::{lead.company.strip().casefold()}"

    return None
