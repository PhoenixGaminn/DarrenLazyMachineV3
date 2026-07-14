from automation.browser import get_officeally_page
from automation.repositories.patient_repository import (
    PatientRepository,
)
from automation.repositories.payer_repository import (
    PayerRepository,
)
from automation.workflows.claim_workflow import (
    ClaimWorkflow,
)

from scripts.config_loader import load_settings


def main():
    patient_repo = PatientRepository(
        "Test_Claims.xlsx"
    )
    patient = patient_repo.first()

    settings = load_settings()
    claim_defaults = settings["claim_defaults"]

    payer_repo = PayerRepository()
    payer = payer_repo.get(
        settings["active_payer"]
    )

    playwright, browser, page = (
        get_officeally_page()
    )

    try:
        workflow = ClaimWorkflow(
            page=page,
            payer=payer,
            claim_defaults=claim_defaults,
            pause_for_review=True,
        )

        total_pages = workflow.process_patient(
            patient
        )

        print()
        print(
            f"Test completed successfully. "
            f"Created {total_pages} draft claim page(s)."
        )

        input(
            "Review the drafts, then press Enter "
            "to finish..."
        )

    finally:
        try:
            playwright.stop()
        except Exception:
            pass


if __name__ == "__main__":
    main()