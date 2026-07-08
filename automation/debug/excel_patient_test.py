from automation.browser import get_officeally_page
from automation.pages.blank_claim_page import BlankClaimPage
from automation.repositories.patient_repository import PatientRepository


def main():
    repo = PatientRepository("Test_Claims.xlsx")
    patient = repo.first()

    print("Testing patient:")
    print(patient)

    playwright, browser, page = get_officeally_page()

    try:
        blank_claim = BlankClaimPage(page)

        blank_claim.fill_patient(patient)
        blank_claim.fill_static_header_fields()
        blank_claim.fill_referring_provider()
        blank_claim.fill_dos_from_test()

        input("Check the claim. Press Enter to finish...")

    finally:
        browser.close()
        playwright.stop()


if __name__ == "__main__":
    main()