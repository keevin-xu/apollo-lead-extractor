from app.core.config import settings
from app.models.search_job import SearchJob
from app.schemas.search_jobs import normalize_string_list
from app.services.query_generation import GeneratedQuerySet

BLOCKED_QUERY_TERMS = {
    "actor",
    "actress",
    "athlete",
    "celebrity",
    "doctor",
    "lawyer",
    "nurse",
    "real estate agent",
}


def validate_generated_query(
    query_set: GeneratedQuerySet, job: SearchJob
) -> GeneratedQuerySet:
    titles = normalize_string_list(query_set.titles)
    keywords = normalize_string_list([*job.skills_keywords, *query_set.keywords])
    exclude_titles = normalize_string_list(
        [*job.exclude_keywords, *query_set.exclude_titles]
    )

    titles = [
        title
        for title in titles
        if not _contains_blocked_term(title) and _is_reasonable_filter(title)
    ]
    keywords = [
        keyword
        for keyword in keywords
        if not _contains_blocked_term(keyword) and _is_reasonable_filter(keyword)
    ]
    exclude_titles = [
        title for title in exclude_titles if _is_reasonable_filter(title)
    ]

    if not titles:
        titles = [job.target_role]

    return GeneratedQuerySet(
        titles=titles[: settings.max_titles_per_job],
        keywords=keywords[: settings.max_keywords_per_job],
        exclude_titles=exclude_titles,
    )


def _contains_blocked_term(value: str) -> bool:
    lowered = value.casefold()
    return any(term in lowered for term in BLOCKED_QUERY_TERMS)


def _is_reasonable_filter(value: str) -> bool:
    return 1 < len(value) <= 80
