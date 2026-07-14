from datetime import datetime

from automation.browser import get_officeally_page
from automation.logging_config import setup_logger
from automation.repositories.patient_repository import (
    PatientRepository,
)
from automation.repositories.payer_repository import (
    PayerRepository,
)
from automation.validators.claim_preflight import (
    ClaimPreflightValidator,
)
from automation.workflows.claim_workflow import (
    ClaimWorkflow,
)

from scripts.config_loader import load_settings


def format_duration(total_seconds):
    total_seconds = max(0, int(total_seconds))

    hours, remainder = divmod(
        total_seconds,
        3600,
    )

    minutes, seconds = divmod(
        remainder,
        60,
    )

    if hours:
        return f"{hours}h {minutes}m {seconds}s"

    if minutes:
        return f"{minutes}m {seconds}s"

    return f"{seconds}s"


def main():
    settings = load_settings()

    # =====================================================
    # Logging
    # =====================================================

    logging_settings = settings.get(
        "logging",
        {},
    )

    logger = setup_logger(
        log_folder=logging_settings.get(
            "log_folder",
            "logs",
        ),
        log_level=logging_settings.get(
            "log_level",
            "INFO",
        ),
    )

    # =====================================================
    # Load Patients
    # =====================================================

    claim_defaults = settings["claim_defaults"]

    patient_repo = PatientRepository(
        settings.get(
            "claim_input_filename",
            "Test_Claims.xlsx",
        )
    )

    all_patients = patient_repo.all()

    # =====================================================
    # Batch Settings
    # =====================================================

    batch_settings = settings.get(
        "batch_processing",
        {},
    )

    start_index = int(
        batch_settings.get(
            "start_patient_index",
            0,
        )
    )

    maximum_patients = int(
        batch_settings.get(
            "maximum_patients",
            0,
        )
    )

    stop_on_error = batch_settings.get(
        "stop_on_error",
        True,
    )

    patients = all_patients[start_index:]

    if maximum_patients > 0:
        patients = patients[:maximum_patients]

    if not patients:
        raise ValueError(
            "No patients were available for processing."
        )

    # =====================================================
    # Payer
    # =====================================================

    payer_repo = PayerRepository()

    payer = payer_repo.get(
        settings["active_payer"]
    )

    # =====================================================
    # Automation Settings
    # =====================================================

    automation_settings = settings.get(
        "automation",
        {},
    )

    pause_for_review = automation_settings.get(
        "pause_for_review",
        True,
    )

    # =====================================================
    # Preflight Validation
    # =====================================================

    validator = ClaimPreflightValidator()

    validation_results = validator.validate_all(
        patients,
        start_index=start_index,
    )

    invalid_results = [
        result
        for result in validation_results
        if not result["is_valid"]
    ]

    if invalid_results:
        print()
        print("=" * 60)
        print("PREFLIGHT VALIDATION FAILED")
        print("=" * 60)

        for result in invalid_results:
            print(
                f"Patient {result['patient_number']} | "
                f"{result['name']} | "
                f"ID: {result['insured_id']}"
            )

            for error in result["errors"]:
                print(f"  - {error}")

            print()

            logger.error(
                "Preflight patient failed | "
                "number=%s | insured_id=%s | "
                "name=%s | errors=%s",
                result["patient_number"],
                result["insured_id"],
                result["name"],
                "; ".join(result["errors"]),
            )

        raise ValueError(
            "Fix the preflight validation errors "
            "before starting claim automation."
        )

    logger.info(
        "Preflight validation passed | patients=%s",
        len(validation_results),
    )

    # =====================================================
    # Browser
    # =====================================================

    playwright, browser, page = (
        get_officeally_page()
    )

    # =====================================================
    # Counters
    # =====================================================

    total_patients = len(patients)
    completed_patients = 0
    failed_patients = 0
    total_claim_pages = 0
    failed_records = []

    run_started_at = datetime.now()

    current_patient_number = 0
    current_patient_name = ""

    # =====================================================
    # Progress Callback
    # =====================================================

    def console_progress(event):
        step = event.get("step", "")
        message = event.get("message", "")

        elapsed_seconds = (
            datetime.now() - run_started_at
        ).total_seconds()

        print()
        print("-" * 60)

        if current_patient_number:
            print(
                f"Patient: "
                f"{current_patient_number} "
                f"of {total_patients}"
            )

        if current_patient_name:
            print(
                f"Current: {current_patient_name}"
            )

        print(f"Step: {message}")
        print(
            f"Completed: {completed_patients}"
        )
        print(
            f"Failed: {failed_patients}"
        )
        print(
            f"Claim pages: {total_claim_pages}"
        )
        print(
            f"Elapsed: "
            f"{format_duration(elapsed_seconds)}"
        )
        print("-" * 60)

        logger.info(
            "Progress | step=%s | message=%s | "
            "patient_number=%s | patient=%s",
            step,
            message,
            current_patient_number,
            current_patient_name,
        )

    try:
        workflow = ClaimWorkflow(
            page=page,
            payer=payer,
            claim_defaults=claim_defaults,
            pause_for_review=pause_for_review,
            progress_callback=console_progress,
        )

        logger.info(
            "Claim run started | "
            "patients=%s | payer=%s",
            total_patients,
            settings["active_payer"],
        )

        # =================================================
        # Process Patients
        # =================================================

        for patient_offset, patient in enumerate(
            patients,
            start=1,
        ):
            actual_patient_number = (
                start_index + patient_offset
            )

            current_patient_number = patient_offset
            current_patient_name = (
                f"{patient.last_name}, "
                f"{patient.first_name}"
            )

            patient_started_at = datetime.now()

            logger.info(
                "Starting patient | "
                "number=%s | insured_id=%s | name=%s",
                actual_patient_number,
                patient.insured_id,
                current_patient_name,
            )

            try:
                pages_created = (
                    workflow.process_patient(
                        patient
                    )
                )

                total_claim_pages += pages_created
                completed_patients += 1

                patient_elapsed = (
                    datetime.now() - patient_started_at
                ).total_seconds()

                logger.info(
                    "Patient completed | "
                    "number=%s | insured_id=%s | "
                    "name=%s | pages=%s | elapsed=%s",
                    actual_patient_number,
                    patient.insured_id,
                    current_patient_name,
                    pages_created,
                    format_duration(patient_elapsed),
                )

            except Exception as error:
                failed_patients += 1

                failed_record = {
                    "patient_number": (
                        actual_patient_number
                    ),
                    "insured_id": patient.insured_id,
                    "name": current_patient_name,
                    "error": str(error),
                }

                failed_records.append(
                    failed_record
                )

                logger.exception(
                    "Patient failed | "
                    "number=%s | insured_id=%s | "
                    "name=%s",
                    actual_patient_number,
                    patient.insured_id,
                    current_patient_name,
                )

                if stop_on_error:
                    raise

                logger.warning(
                    "Continuing to next patient"
                )

        # =================================================
        # Final Summary
        # =================================================

        elapsed_seconds = (
            datetime.now() - run_started_at
        ).total_seconds()

        average_seconds = (
            elapsed_seconds / completed_patients
            if completed_patients
            else 0
        )

        continuation_claims = max(
            0,
            total_claim_pages - completed_patients,
        )

        logger.info(
            "Claim run completed | "
            "completed=%s | failed=%s | "
            "pages=%s | elapsed=%s",
            completed_patients,
            failed_patients,
            total_claim_pages,
            format_duration(elapsed_seconds),
        )

        print()
        print("=" * 60)
        print("DARREN LAZY MACHINE")
        print("RUN SUMMARY")
        print("=" * 60)
        print(
            f"Patients selected:       "
            f"{total_patients}"
        )
        print(
            f"Patients completed:      "
            f"{completed_patients}"
        )
        print(
            f"Patients failed:         "
            f"{failed_patients}"
        )
        print()
        print(
            f"Initial claims:          "
            f"{completed_patients}"
        )
        print(
            f"Continuation claims:     "
            f"{continuation_claims}"
        )
        print(
            f"Total claim pages:       "
            f"{total_claim_pages}"
        )
        print()
        print(
            f"Elapsed time:            "
            f"{format_duration(elapsed_seconds)}"
        )
        print(
            f"Average per patient:     "
            f"{format_duration(average_seconds)}"
        )
        print("=" * 60)

        if failed_records:
            print()
            print("FAILED PATIENTS")
            print("-" * 60)

            for record in failed_records:
                print(
                    f"Patient "
                    f"{record['patient_number']} | "
                    f"{record['name']} | "
                    f"ID: {record['insured_id']}"
                )
                print(
                    f"Reason: {record['error']}"
                )
                print()

        if pause_for_review:
            input(
                "Review the saved drafts, then "
                "press Enter to finish..."
            )

    finally:
        try:
            playwright.stop()
        except Exception:
            pass


if __name__ == "__main__":
    main()