from automation.browser import get_officeally_page
from automation.pages.blank_claim_page import BlankClaimPage


def main():
    playwright, browser, page = get_officeally_page()

    try:
        blank_claim = BlankClaimPage(page)

        blank_claim.fill_patient(
            insured_id="123456789",
            last_name="Smith",
            first_name="John",
            middle_initial="A",
            dob="11171990",
            address="123 Main St",
            city="Corona",
            zip_code="92881",
        )

        blank_claim.fill_static_header_fields()
        blank_claim.fill_referring_provider()
        blank_claim.fill_insurance_plan_name()

        input("Check the patient section. Press Enter to finish...")

    finally:
        browser.close()
        playwright.stop()


if __name__ == "__main__":
    main()