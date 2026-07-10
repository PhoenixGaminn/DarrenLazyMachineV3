from automation.browser import get_officeally_page
from automation.pages.blank_claim_page import BlankClaimPage
from automation.repositories.patient_repository import PatientRepository
from automation.repositories.payer_repository import PayerRepository

from scripts.config_loader import load_settings


def main():
    # Load test patient
    patient_repo = PatientRepository("Test_Claims.xlsx")
    patient = patient_repo.first()

    # Load settings
    settings = load_settings()
    claim_defaults = settings["claim_defaults"]

    # Load payer
    payer_repo = PayerRepository()
    payer = payer_repo.get(settings["active_payer"])

    # Load static claim sections
    facility = claim_defaults["facility"]
    billing_provider = claim_defaults["billing_provider"]

    print()
    print("Testing patient:")
    print(patient)
    print()

    print("Using payer:")
    print(payer)
    print()

    playwright, browser, page = get_officeally_page()

    try:
        blank_claim = BlankClaimPage(page)

        print("Filling patient information...")
        blank_claim.fill_patient(patient)

        print("Filling payer information...")
        blank_claim.fill_payer(payer)

        print("Filling static header...")
        blank_claim.fill_static_header_fields()

        print("Filling referring provider...")
        blank_claim.fill_referring_provider()

        print("Filling diagnoses...")
        blank_claim.fill_diagnoses(patient.dx_codes)

        print("Filling CPT lines...")
        blank_claim.fill_cpt_lines(
            patient,
            claim_defaults,
        )

        print("Filling facility information...")
        blank_claim.fill_facility(facility)

        print("Filling billing provider...")
        blank_claim.fill_billing_provider(
            billing_provider
        )

        print("Filling payment fields...")
        blank_claim.fill_payment_fields(
            claim_defaults
        )

        print()
        print("Test claim fill completed.")
        input("Review the claim, then press Enter to close...")

    finally:
        browser.close()
        playwright.stop()


if __name__ == "__main__":
    main()