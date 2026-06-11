from app.models.lead import Lead
from app.services.export import CSV_COLUMNS, csv_filename, leads_to_csv


def test_leads_to_csv_uses_stable_columns():
    csv_output = leads_to_csv(
        [
            Lead(
                name="Jane Doe",
                title="Platform Engineer",
                company="Acme Cloud",
                company_domain="acmecloud.com",
                location="Austin, TX",
                linkedin_url="https://linkedin.com/in/janedoe",
                email="jane@acmecloud.com",
                email_status="verified",
                source="apollo",
            )
        ]
    )

    assert csv_output.splitlines()[0] == ",".join(CSV_COLUMNS)
    assert "jane@acmecloud.com" in csv_output
    assert '"Austin, TX"' in csv_output


def test_csv_filename_sanitizes_job_id():
    assert csv_filename("search_123") == "search_123_leads.csv"
    assert csv_filename("search/123") == "search123_leads.csv"
