from app.models.generated_query import GeneratedQuery
from app.services.apollo import ApolloEnrichedPerson, ApolloSearchCandidate


class FakeQueryGenerator:
    def generate_and_save(self, db, job):
        generated_query = GeneratedQuery(
            job_id=job.id,
            titles_json=["Platform Engineer", "Infrastructure Engineer"],
            keywords_json=["Kubernetes", "Terraform"],
            industries_json=job.industry,
            exclude_titles_json=["Recruiter"],
            raw_ai_output='{"source":"fake"}',
        )
        db.add(generated_query)
        db.commit()
        db.refresh(generated_query)
        return generated_query


class BrokenQueryGenerator:
    def generate_and_save(self, db, job):
        raise RuntimeError("mock failure")


class FakeApolloClient:
    def search_people(self, job, titles, keywords):
        return [
            ApolloSearchCandidate(
                apollo_person_id="p1",
                name="Jane Doe",
                title="Platform Engineer",
                company="Acme Cloud",
                company_domain="acmecloud.com",
                location="Austin, TX",
                linkedin_url="https://linkedin.com/in/janedoe",
                raw_json={"id": "p1"},
            ),
            ApolloSearchCandidate(
                apollo_person_id="p2",
                name="Sales Inbox",
                title="Platform Engineer",
                company="Acme Cloud",
                company_domain="acmecloud.com",
                location="Austin, TX",
                linkedin_url="https://linkedin.com/in/sales",
                raw_json={"id": "p2"},
            ),
        ]

    def enrich_people(self, candidates):
        return [
            ApolloEnrichedPerson(
                apollo_person_id="p1",
                name="Jane Doe",
                title="Platform Engineer",
                company="Acme Cloud",
                company_domain="acmecloud.com",
                location="Austin, TX",
                linkedin_url="https://linkedin.com/in/janedoe",
                email="jane@acmecloud.com",
                email_status="verified",
                raw_json={"id": "p1"},
            ),
            ApolloEnrichedPerson(
                apollo_person_id="p2",
                name="Sales Inbox",
                title="Platform Engineer",
                company="Acme Cloud",
                company_domain="acmecloud.com",
                location="Austin, TX",
                linkedin_url="https://linkedin.com/in/sales",
                email="sales@acmecloud.com",
                email_status="verified",
                raw_json={"id": "p2"},
            ),
        ]
