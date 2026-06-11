from app.models.raw_candidate import RawCandidate
from app.models.search_job import SearchJob
from app.services.apollo import (
    build_people_enrichment_params,
    build_people_search_params,
    parse_people_enrichment_response,
    parse_people_search_response,
)


def test_build_people_search_params_maps_supported_filters():
    job = SearchJob(
        id="search_test",
        target_role="Engineer",
        location="United States",
        industry=["cloud"],
        seniority=["staff", "director"],
        company_size=["51-200"],
        skills_keywords=[],
        exclude_keywords=[],
        target_leads=10,
    )

    params = build_people_search_params(job, ["Platform Engineer"], ["Kubernetes"])

    assert ("person_titles[]", "Platform Engineer") in params
    assert ("q_keywords", "Kubernetes cloud") in params
    assert ("person_locations[]", "United States") in params
    assert ("person_seniorities[]", "senior") in params
    assert ("person_seniorities[]", "director") in params
    assert ("organization_num_employees_ranges[]", "51,200") in params


def test_parse_people_search_response_normalizes_candidate():
    candidates = parse_people_search_response(
        {
            "people": [
                {
                    "id": "p1",
                    "name": "Jane Doe",
                    "title": "Platform Engineer",
                    "city": "Austin",
                    "state": "TX",
                    "country": "United States",
                    "linkedin_url": "https://linkedin.com/in/janedoe",
                    "organization": {
                        "name": "Acme Cloud",
                        "website_url": "https://www.acmecloud.com/about",
                    },
                }
            ]
        }
    )

    assert candidates[0].apollo_person_id == "p1"
    assert candidates[0].company_domain == "acmecloud.com"
    assert candidates[0].location == "Austin, TX, United States"


def test_build_and_parse_people_enrichment():
    candidate = RawCandidate(
        apollo_person_id="p1",
        name="Jane Doe",
        company="Acme Cloud",
        company_domain="acmecloud.com",
        linkedin_url="https://linkedin.com/in/janedoe",
        raw_json={"title": "Engineer"},
    )

    params = build_people_enrichment_params(candidate)
    enriched = parse_people_enrichment_response(
        {
            "person": {
                "id": "p1",
                "name": "Jane Doe",
                "title": "Platform Engineer",
                "email": "JANE@ACMECLOUD.COM",
                "email_status": "verified",
                "organization": {"name": "Acme Cloud"},
            }
        },
        fallback=candidate,
    )

    assert params["id"] == "p1"
    assert params["domain"] == "acmecloud.com"
    assert enriched.email == "jane@acmecloud.com"
    assert enriched.email_status == "verified"
