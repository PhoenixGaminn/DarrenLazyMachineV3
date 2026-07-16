from automation.repositories.patient_repository import (
    PatientRepository,
)

from scripts.excel_reader import read_workbook
from scripts.excel_writer import save_output
from scripts.parser import build_data_entry


def prepare_claim_data(source_file):
    raw_data, address_raw = read_workbook(
        source_file
    )

    (
        data_entry,
        address_debug,
        unmatched,
        additional_dx_pages,
        validation_report,
    ) = build_data_entry(
        raw_data,
        address_raw,
    )

    output_file = save_output(
        source_file,
        data_entry,
        address_debug,
        unmatched,
        additional_dx_pages,
        validation_report,
    )

    patient_repo = PatientRepository(
        output_file
    )

    return {
        "source_file": source_file,
        "output_file": output_file,
        "patients": patient_repo.all(),
        "patient_count": patient_repo.count(),
        "validation_issue_count": len(
            validation_report
        ),
        "unmatched_address_count": len(
            unmatched
        ),
        "additional_dx_page_count": len(
            additional_dx_pages
        ),
    }