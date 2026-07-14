from automation.browser import get_officeally_page
from automation.pages.blank_claim_page import BlankClaimPage
from automation.pages.claim_home_page import ClaimHomePage
from automation.repositories.patient_repository import PatientRepository
from automation.repositories.payer_repository import PayerRepository

from scripts.config_loader import load_settings


def split_diagnoses(dx_codes, page_size=12):
    """
    Splits all diagnosis codes into groups of 12.

    Example:
        DX1-DX12   -> page 1
        DX13-DX24  -> continuation page 1
        DX25-DX36  -> continuation page 2
    """
    cleaned_codes = [
        str(dx).strip()
        for dx in dx_codes
        if dx and str(dx).strip()
    ]

    return [
        cleaned_codes[start:start + page_size]
        for start in range(0, len(cleaned_codes), page_size)
    ]


def main():
    # ---------------------------------
    # Load patient and configuration
    # ---------------------------------

    patient_repo = PatientRepository("Test_Claims.xlsx")
    patient = patient_repo.first()

    settings = load_settings()
    claim_defaults = settings["claim_defaults"]

    payer_repo = PayerRepository()
    payer = payer_repo.get(settings["active_payer"])

    facility = claim_defaults["facility"]
    billing_provider = claim_defaults["billing_provider"]

    diagnosis_pages = split_diagnoses(
        patient.dx_codes,
        page_size=12,
    )

    if not diagnosis_pages:
        raise ValueError(
            "The selected patient has no diagnosis codes."
        )

    print()
    print("=" * 60)
    print("FULL CLAIM FLOW TEST")
    print("=" * 60)
    print(
        f"Patient: {patient.last_name}, "
        f"{patient.first_name}"
    )
    print(f"Total diagnoses: {len(patient.dx_codes)}")
    print(f"Required claim pages: {len(diagnosis_pages)}")
    print(f"Regular CPT lines: {len(patient.procedures)}")
    print("=" * 60)
    print()

    playwright, browser, page = get_officeally_page()

    try:
        claim_home = ClaimHomePage(page)
        blank_claim = BlankClaimPage(page)

        # =================================
        # PAGE 1 — FULL CLAIM
        # =================================

        print("Creating page 1...")
        claim_home.create_blank_claim()

        print("Filling patient information...")
        blank_claim.fill_patient(patient)

        print("Filling payer information...")
        blank_claim.fill_payer(payer)

        print("Filling static header...")
        blank_claim.fill_static_header_fields()

        print("Filling referring provider...")
        blank_claim.fill_referring_provider()

        print(
            f"Filling page 1 diagnoses "
            f"({len(diagnosis_pages[0])} codes)..."
        )
        blank_claim.fill_diagnoses(
            diagnosis_pages[0]
        )

        print(
            f"Filling regular CPT lines "
            f"({len(patient.procedures)} lines)..."
        )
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
        input(
            "Review page 1. Press Enter to save it as a draft..."
        )

        claim_home.save_draft()

        print("Page 1 saved.")
        print()

        # =================================
        # CONTINUATION CLAIMS
        # =================================

        continuation_settings = claim_defaults.get(
            "continuation_page",
            {},
        )

        continuation_enabled = continuation_settings.get(
            "enabled",
            True,
        )

        remaining_pages = diagnosis_pages[1:]

        if remaining_pages and not continuation_enabled:
            raise ValueError(
                "The patient has more than 12 diagnoses, "
                "but continuation pages are disabled "
                "in settings.json."
            )

        for page_number, continuation_dx in enumerate(
            remaining_pages,
            start=2,
        ):
            print("=" * 60)
            print(
                f"Creating continuation page "
                f"{page_number} of {len(diagnosis_pages)}"
            )
            print(
                f"Diagnoses on this page: "
                f"{len(continuation_dx)}"
            )
            print("=" * 60)

            claim_home.create_blank_claim()

            blank_claim.fill_continuation_claim(
                patient=patient,
                payer=payer,
                diagnoses=continuation_dx,
                claim_defaults=claim_defaults,
            )

            print()
            input(
                f"Review continuation page {page_number}. "
                "Press Enter to save it as a draft..."
            )

            claim_home.save_draft()

            print(
                f"Continuation page {page_number} saved."
            )
            print()

        print("=" * 60)
        print("FULL CLAIM FLOW COMPLETED")
        print("=" * 60)
        print(
            f"Total claim pages created: "
            f"{len(diagnosis_pages)}"
        )
        print(
            f"Continuation pages created: "
            f"{len(remaining_pages)}"
        )
        print()

        input(
            "Review the saved drafts. "
            "Press Enter to finish the test..."
        )

    finally:
        # This script attaches to an existing Edge session through CDP.
        # Do not call browser.close(), because that can close or detach
        # the shared Edge debugging session.
        try:
            playwright.stop()
        except Exception:
            pass


if __name__ == "__main__":
    main()