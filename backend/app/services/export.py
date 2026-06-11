import csv
from io import StringIO

from app.models.lead import Lead

CSV_COLUMNS = [
    "Name",
    "Title",
    "Company",
    "Company domain",
    "Location",
    "LinkedIn URL",
    "Work email",
    "Email status",
    "Source",
]


def leads_to_csv(leads: list[Lead]) -> str:
    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=CSV_COLUMNS)
    writer.writeheader()

    for lead in leads:
        writer.writerow(
            {
                "Name": lead.name or "",
                "Title": lead.title or "",
                "Company": lead.company or "",
                "Company domain": lead.company_domain or "",
                "Location": lead.location or "",
                "LinkedIn URL": lead.linkedin_url or "",
                "Work email": lead.email or "",
                "Email status": lead.email_status or "",
                "Source": lead.source or "",
            }
        )

    return output.getvalue()


def csv_filename(job_id: str) -> str:
    safe_job_id = "".join(char for char in job_id if char.isalnum() or char in {"_", "-"})
    return f"{safe_job_id or 'search'}_leads.csv"
