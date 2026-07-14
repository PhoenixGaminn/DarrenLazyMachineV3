from automation.browser import get_officeally_page
from automation.pages.blank_claim_page import BlankClaimPage
from automation.pages.claim_home_page import ClaimHomePage
from automation.repositories.patient_repository import PatientRepository
from automation.repositories.payer_repository import PayerRepository

from scripts.config_loader import load_settings


def main():
    patient_repo = PatientRepository("Test_Claims.xlsx")
    patient = patient_repo.first()

    settings = load_settings()
    claim_defaults = settings["claim_defaults"]

    payer_repo = PayerRepository()
    payer = payer_repo.get(settings["active_payer"])

    diagnosis_pages = [
        patient.dx_codes[start:start + 12]
        for start in range(0, len(patient.dx_codes), 12)
    ]

    if len(diagnosis_pages) < 2:
        raise ValueError(
            "This test patient does not have more than "
            "12 diagnosis codes."
        )

    continuation_diagnoses = diagnosis_pages[1]

    print("All diagnosis codes:")
    print(patient.dx_codes)

    print()
    print("Continuation diagnoses:")
    print(continuation_diagnoses)

    playwright, browser, page = get_officeally_page()

    try:
        claim_home = ClaimHomePage(page)
        blank_claim = BlankClaimPage(page)

        print()
        print("Starting continuation claim test...")
        print(
            f"Patient: {patient.last_name}, "
            f"{patient.first_name}"
        )
        print()

        # Start this test from the Claims Home page.
        claim_home.create_blank_claim()

        blank_claim.fill_continuation_claim(
            patient=patient,
            payer=payer,
            diagnoses=continuation_diagnoses,
            claim_defaults=claim_defaults,
        )

        print()
        print("Continuation claim is ready for review.")

        input(
            "Review the continuation claim. "
            "Press Enter to finish..."
        )

    finally:
        browser.close()
        playwright.stop()


if __name__ == "__main__":
    main()