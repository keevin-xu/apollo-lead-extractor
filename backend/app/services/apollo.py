from dataclasses import dataclass

import httpx

from app.core.config import settings
from app.models.search_job import SearchJob
from app.schemas.search_jobs import normalize_string_list

APOLLO_BASE_URL = "https://api.apollo.io/api/v1"
PEOPLE_SEARCH_PATH = "/mixed_people/api_search"
PEOPLE_ENRICHMENT_PATH = "/people/match"

SUPPORTED_SENIORITIES = {
    "owner",
    "founder",
    "c_suite",
    "partner",
    "vp",
    "head",
    "director",
    "manager",
    "senior",
    "entry",
    "intern",
}

SENIORITY_ALIASES = {
    "c-suite": "c_suite",
    "c suite": "c_suite",
    "executive": "c_suite",
    "vice president": "vp",
    "mid-level": "entry",
    "mid level": "entry",
    "staff": "senior",
}

COMPANY_SIZE_RANGES = {
    "1-10": "1,10",
    "11-50": "11,50",
    "51-200": "51,200",
    "201-1000": "201,1000",
    "1001-5000": "1001,5000",
    "5001-10000": "5001,10000",
    "10000+": "10000,200000",
}


class ApolloAPIError(RuntimeError):
    pass


@dataclass(frozen=True)
class ApolloSearchCandidate:
    apollo_person_id: str | None
    name: str | None
    title: str | None
    company: str | None
    company_domain: str | None
    location: str | None
    linkedin_url: str | None
    raw_json: dict


@dataclass(frozen=True)
class ApolloEnrichedPerson:
    apollo_person_id: str | None
    name: str | None
    title: str | None
    company: str | None
    company_domain: str | None
    location: str | None
    linkedin_url: str | None
    email: str | None
    email_status: str | None
    raw_json: dict


class ApolloClient:
    def __init__(
        self,
        api_key: str | None = None,
        base_url: str = APOLLO_BASE_URL,
        timeout: int = 45,
    ) -> None:
        self.api_key = api_key or settings.apollo_api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def search_people(
        self,
        job: SearchJob,
        titles: list[str],
        keywords: list[str],
        page: int = 1,
    ) -> list[ApolloSearchCandidate]:
        if not self.api_key:
            if settings.app_env == "production":
                raise ApolloAPIError("APOLLO_API_KEY is required in production.")
            return self._fallback_search(job, titles)

        params = build_people_search_params(job, titles, keywords, page=page)
        try:
            response = httpx.post(
                f"{self.base_url}{PEOPLE_SEARCH_PATH}",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Accept": "application/json",
                },
                params=params,
                timeout=self.timeout,
            )
        except httpx.RequestError as exc:
            raise ApolloAPIError(f"Apollo People Search request failed: {exc}") from exc

        try:
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise ApolloAPIError(f"Apollo People Search failed: {response.text}") from exc

        return parse_people_search_response(response.json())

    def enrich_person(self, candidate: "RawCandidate") -> ApolloEnrichedPerson:
        if not self.api_key:
            if settings.app_env == "production":
                raise ApolloAPIError("APOLLO_API_KEY is required in production.")
            return self._fallback_enrich(candidate)

        params = build_people_enrichment_params(candidate)
        try:
            response = httpx.post(
                f"{self.base_url}{PEOPLE_ENRICHMENT_PATH}",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Accept": "application/json",
                },
                params=params,
                timeout=self.timeout,
            )
        except httpx.RequestError as exc:
            raise ApolloAPIError(f"Apollo People Enrichment request failed: {exc}") from exc

        try:
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise ApolloAPIError(
                f"Apollo People Enrichment failed: {response.text}"
            ) from exc

        return parse_people_enrichment_response(response.json(), fallback=candidate)

    def enrich_people(self, candidates: list["RawCandidate"]) -> list[ApolloEnrichedPerson]:
        return [self.enrich_person(candidate) for candidate in candidates]

    def _fallback_search(
        self, job: SearchJob, titles: list[str]
    ) -> list[ApolloSearchCandidate]:
        title = titles[0] if titles else job.target_role
        return [
            ApolloSearchCandidate(
                apollo_person_id="apollo_stub_1",
                name="Jane Doe",
                title=title,
                company="Example Cloud",
                company_domain="examplecloud.com",
                location=job.location,
                linkedin_url="https://www.linkedin.com/in/janedoe",
                raw_json={"source": "development_fallback"},
            )
        ]

    def _fallback_enrich(self, candidate: "RawCandidate") -> ApolloEnrichedPerson:
        domain = candidate.company_domain or "example.com"
        name_slug = (candidate.name or "jane doe").lower().replace(" ", ".")
        return ApolloEnrichedPerson(
            apollo_person_id=candidate.apollo_person_id,
            name=candidate.name,
            title=candidate.title,
            company=candidate.company,
            company_domain=domain,
            location=candidate.location,
            linkedin_url=candidate.linkedin_url,
            email=f"{name_slug}@{domain}",
            email_status="verified",
            raw_json={"source": "development_fallback"},
        )


def build_people_search_params(
    job: SearchJob,
    titles: list[str],
    keywords: list[str],
    page: int = 1,
) -> list[tuple[str, str | int | bool]]:
    params: list[tuple[str, str | int | bool]] = [
        ("page", page),
        ("per_page", min(settings.max_candidates_per_job, 100)),
        ("include_similar_titles", True),
    ]

    for title in normalize_string_list(titles):
        params.append(("person_titles[]", title))

    keyword_query = " ".join(normalize_string_list([*keywords, *job.industry]))
    if keyword_query:
        params.append(("q_keywords", keyword_query))

    if job.location:
        params.append(("person_locations[]", job.location))

    for seniority in normalize_seniorities(job.seniority):
        params.append(("person_seniorities[]", seniority))

    for company_size in normalize_company_sizes(job.company_size):
        params.append(("organization_num_employees_ranges[]", company_size))

    return params


def normalize_seniorities(values: list[str]) -> list[str]:
    normalized: list[str] = []
    for value in values:
        key = value.strip().casefold().replace("_", " ")
        seniority = SENIORITY_ALIASES.get(key, key.replace(" ", "_"))
        if seniority in SUPPORTED_SENIORITIES and seniority not in normalized:
            normalized.append(seniority)
    return normalized


def normalize_company_sizes(values: list[str]) -> list[str]:
    normalized: list[str] = []
    for value in values:
        company_size = COMPANY_SIZE_RANGES.get(value.strip())
        if company_size and company_size not in normalized:
            normalized.append(company_size)
    return normalized


def parse_people_search_response(response_json: dict) -> list[ApolloSearchCandidate]:
    people = (
        response_json.get("people")
        or response_json.get("contacts")
        or response_json.get("results")
        or []
    )
    return [parse_person(person) for person in people if isinstance(person, dict)]


def parse_person(person: dict) -> ApolloSearchCandidate:
    organization = person.get("organization") or {}
    account = person.get("account") or {}

    company = (
        organization.get("name")
        or account.get("name")
        or person.get("organization_name")
        or person.get("company")
    )
    company_domain = (
        organization.get("primary_domain")
        or organization.get("website_url")
        or account.get("primary_domain")
        or account.get("website_url")
        or person.get("organization_domain")
        or person.get("company_domain")
    )

    return ApolloSearchCandidate(
        apollo_person_id=person.get("id") or person.get("person_id"),
        name=person.get("name"),
        title=person.get("title"),
        company=company,
        company_domain=_clean_domain(company_domain),
        location=_format_location(person),
        linkedin_url=person.get("linkedin_url") or person.get("linkedin_url_cleaned"),
        raw_json=person,
    )


def build_people_enrichment_params(candidate: "RawCandidate") -> dict[str, str | bool]:
    params: dict[str, str | bool] = {
        "reveal_personal_emails": False,
        "reveal_phone_number": False,
    }

    if candidate.apollo_person_id:
        params["id"] = candidate.apollo_person_id
    if candidate.linkedin_url:
        params["linkedin_url"] = candidate.linkedin_url
    if candidate.company_domain:
        params["domain"] = candidate.company_domain
    if candidate.name:
        params["name"] = candidate.name
    if candidate.company:
        params["organization_name"] = candidate.company

    return params


def parse_people_enrichment_response(
    response_json: dict, fallback: "RawCandidate"
) -> ApolloEnrichedPerson:
    person = response_json.get("person") or response_json.get("contact") or response_json
    if not isinstance(person, dict):
        person = {}

    merged_person = {**(fallback.raw_json or {}), **person}
    search_candidate = parse_person(merged_person)
    organization = person.get("organization") or {}
    account = person.get("account") or {}
    company_domain = (
        search_candidate.company_domain
        or fallback.company_domain
        or _clean_domain(organization.get("website_url"))
        or _clean_domain(account.get("website_url"))
    )

    return ApolloEnrichedPerson(
        apollo_person_id=search_candidate.apollo_person_id or fallback.apollo_person_id,
        name=search_candidate.name or fallback.name,
        title=search_candidate.title or fallback.title,
        company=search_candidate.company or fallback.company,
        company_domain=company_domain,
        location=search_candidate.location or fallback.location,
        linkedin_url=search_candidate.linkedin_url or fallback.linkedin_url,
        email=_clean_email(person.get("email") or person.get("email_address")),
        email_status=normalize_email_status(
            person.get("email_status")
            or person.get("contact_email_status")
            or person.get("email_status_cd")
        ),
        raw_json=response_json,
    )


def _format_location(person: dict) -> str | None:
    location = person.get("location")
    if location:
        return location

    parts = [
        person.get("city"),
        person.get("state"),
        person.get("country"),
    ]
    formatted = ", ".join(part for part in parts if part)
    return formatted or None


def _clean_domain(value: str | None) -> str | None:
    if not value:
        return None
    cleaned = value.removeprefix("https://").removeprefix("http://")
    cleaned = cleaned.removeprefix("www.").split("/")[0]
    return cleaned or None


def _clean_email(value: str | None) -> str | None:
    if not value:
        return None
    cleaned = value.strip().lower()
    return cleaned or None


def normalize_email_status(value: str | None) -> str | None:
    if not value:
        return None
    return value.strip().lower().replace("_", " ")


from app.models.raw_candidate import RawCandidate  # noqa: E402
