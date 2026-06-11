import pytest

from app.schemas.search_jobs import SearchJobCreate


def test_search_job_create_cleans_lists_and_strings():
    payload = SearchJobCreate(
        target_role="  Infrastructure developer  ",
        location="  United States  ",
        industry=["Cloud", "cloud", "  B2B SaaS  "],
        skills_keywords=["AWS", " aws ", "Kubernetes"],
    )

    assert payload.target_role == "Infrastructure developer"
    assert payload.location == "United States"
    assert payload.industry == ["Cloud", "B2B SaaS"]
    assert payload.skills_keywords == ["AWS", "Kubernetes"]


def test_search_job_create_rejects_invalid_target_leads():
    with pytest.raises(ValueError):
        SearchJobCreate(target_role="Engineer", target_leads=0)
