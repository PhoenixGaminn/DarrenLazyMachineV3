from automation.pages.blank_claim_page import BlankClaimPage
from automation.pages.claim_home_page import ClaimHomePage


class ClaimWorkflow:
    def __init__(
        self,
        page,
        payer,
        claim_defaults,
        pause_for_review=True,
        progress_callback=None,
    ):
        self.page = page
        self.payer = payer
        self.claim_defaults = claim_defaults
        self.pause_for_review = pause_for_review
        self.progress_callback = progress_callback

        self.claim_home = ClaimHomePage(page)
        self.blank_claim = BlankClaimPage(page)

    # =====================================================
    # Progress Reporting
    # =====================================================

    def report_progress(
        self,
        step,
        message,
        **details,
    ):
        """
        Reports workflow progress to the console, GUI,
        or any other listener supplied by the caller.
        """

        if self.progress_callback is None:
            return

        event = {
            "step": step,
            "message": message,
        }

        event.update(details)

        self.progress_callback(event)

    # =====================================================
    # Diagnosis Paging
    # =====================================================

    @staticmethod
    def split_diagnoses(
        dx_codes,
        page_size=12,
    ):
        cleaned_codes = [
            str(dx).strip()
            for dx in dx_codes
            if dx and str(dx).strip()
        ]

        return [
            cleaned_codes[start:start + page_size]
            for start in range(
                0,
                len(cleaned_codes),
                page_size,
            )
        ]

    # =====================================================
    # Review Pause
    # =====================================================

    def pause(self, message):
        if self.pause_for_review:
            input(message)

    # =====================================================
    # Patient Validation
    # =====================================================

    def validate_patient(self, patient):
        required_fields = {
            "insured_id": patient.insured_id,
            "last_name": patient.last_name,
            "first_name": patient.first_name,
            "dob": patient.dob,
            "address": patient.address,
            "city": patient.city,
            "zip_code": patient.zip_code,
            "insurance_name": patient.insurance_name,
            "provider_npi": patient.provider_npi,
        }

        missing_fields = [
            field_name
            for field_name, value in required_fields.items()
            if not value or not str(value).strip()
        ]

        if missing_fields:
            raise ValueError(
                "Missing required patient field(s): "
                + ", ".join(missing_fields)
            )

        if not patient.dx_codes:
            raise ValueError(
                "Patient has no diagnosis codes."
            )

        if not patient.procedures:
            raise ValueError(
                "Patient has no CPT procedures."
            )

    # =====================================================
    # Initial Claim
    # =====================================================

    def fill_initial_claim(
        self,
        patient,
        diagnoses,
    ):
        self.report_progress(
            step="create_initial_claim",
            message="Creating initial claim",
        )

        self.claim_home.create_blank_claim()

        self.report_progress(
            step="patient_information",
            message="Filling patient information",
        )
        self.blank_claim.fill_patient(patient)

        self.report_progress(
            step="payer_information",
            message="Filling payer information",
        )
        self.blank_claim.fill_payer(self.payer)

        self.report_progress(
            step="claim_header",
            message="Filling claim header",
        )
        self.blank_claim.fill_static_header_fields()

        self.report_progress(
            step="referring_provider",
            message="Filling referring provider",
        )
        self.blank_claim.fill_referring_provider(
            referring_provider=self.claim_defaults[
                "referring_provider"
            ],
        )

        self.report_progress(
            step="diagnoses",
            message=(
                f"Filling {len(diagnoses)} diagnosis code(s)"
            ),
            diagnosis_count=len(diagnoses),
        )
        self.blank_claim.fill_diagnoses(diagnoses)

        self.report_progress(
            step="cpt_lines",
            message=(
                f"Filling {len(patient.procedures)} CPT line(s)"
            ),
            cpt_count=len(patient.procedures),
        )
        self.blank_claim.fill_cpt_lines(
            patient,
            self.claim_defaults,
        )

        self.report_progress(
            step="facility",
            message="Filling facility information",
        )
        self.blank_claim.fill_facility(
            self.claim_defaults["facility"]
        )

        self.report_progress(
            step="billing_provider",
            message="Filling billing provider",
        )
        self.blank_claim.fill_billing_provider(
            self.claim_defaults["billing_provider"]
        )

        self.report_progress(
            step="payment",
            message="Filling payment fields",
        )
        self.blank_claim.fill_payment_fields(
            self.claim_defaults
        )

        self.report_progress(
            step="initial_claim_ready",
            message="Initial claim is ready to save",
        )

    # =====================================================
    # Continuation Claim
    # =====================================================

    def fill_continuation_claim(
        self,
        patient,
        diagnoses,
        page_number,
        total_pages,
    ):
        self.report_progress(
            step="create_continuation_claim",
            message=(
                f"Creating continuation page "
                f"{page_number} of {total_pages}"
            ),
            page_number=page_number,
            total_pages=total_pages,
        )

        self.claim_home.create_blank_claim()

        self.blank_claim.fill_continuation_claim(
            patient=patient,
            payer=self.payer,
            diagnoses=diagnoses,
            claim_defaults=self.claim_defaults,
        )

        self.report_progress(
            step="continuation_claim_ready",
            message=(
                f"Continuation page {page_number} "
                "is ready to save"
            ),
            page_number=page_number,
            total_pages=total_pages,
        )

    # =====================================================
    # Complete Patient Workflow
    # =====================================================

    def process_patient(self, patient):
        self.validate_patient(patient)

        diagnosis_pages = self.split_diagnoses(
            patient.dx_codes,
            page_size=12,
        )

        if not diagnosis_pages:
            raise ValueError(
                f"{patient.last_name}, "
                f"{patient.first_name} has no diagnoses."
            )

        continuation_settings = (
            self.claim_defaults.get(
                "continuation_page",
                {},
            )
        )

        if (
            len(diagnosis_pages) > 1
            and not continuation_settings.get(
                "enabled",
                True,
            )
        ):
            raise ValueError(
                "Continuation pages are required but "
                "disabled in settings.json."
            )

        patient_name = (
            f"{patient.last_name}, "
            f"{patient.first_name}"
        )

        self.report_progress(
            step="patient_started",
            message=f"Processing {patient_name}",
            patient_name=patient_name,
            insured_id=patient.insured_id,
            total_pages=len(diagnosis_pages),
        )

        # Page 1
        self.fill_initial_claim(
            patient,
            diagnosis_pages[0],
        )

        self.pause(
            "Review page 1. "
            "Press Enter to save it as a draft..."
        )

        self.report_progress(
            step="saving_initial_claim",
            message="Saving initial claim as draft",
        )

        self.claim_home.save_draft()

        self.report_progress(
            step="initial_claim_saved",
            message="Initial claim saved",
            claim_pages_created=1,
        )

        # Continuation pages
        for page_number, diagnoses in enumerate(
            diagnosis_pages[1:],
            start=2,
        ):
            self.fill_continuation_claim(
                patient=patient,
                diagnoses=diagnoses,
                page_number=page_number,
                total_pages=len(diagnosis_pages),
            )

            self.pause(
                f"Review continuation page "
                f"{page_number}. "
                "Press Enter to save it as a draft..."
            )

            self.report_progress(
                step="saving_continuation_claim",
                message=(
                    f"Saving continuation page "
                    f"{page_number}"
                ),
                page_number=page_number,
                total_pages=len(diagnosis_pages),
            )

            self.claim_home.save_draft()

            self.report_progress(
                step="continuation_claim_saved",
                message=(
                    f"Continuation page "
                    f"{page_number} saved"
                ),
                page_number=page_number,
                total_pages=len(diagnosis_pages),
                claim_pages_created=page_number,
            )

        self.report_progress(
            step="patient_completed",
            message=(
                f"Completed {patient_name}"
            ),
            patient_name=patient_name,
            insured_id=patient.insured_id,
            claim_pages=len(diagnosis_pages),
        )

        return len(diagnosis_pages)