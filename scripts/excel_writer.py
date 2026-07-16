import os

import pandas as pd
from openpyxl.styles import Font, PatternFill

from scripts.config_loader import load_settings


def save_output(
    input_file,
    data_entry,
    address_debug,
    unmatched,
    additional_dx_pages,
    validation_report,
):
    settings = load_settings()

    output_file = os.path.join(
        os.path.dirname(input_file),
        settings.get(
            "output_filename",
            "Output_DataEntry.xlsx",
        ),
    )

    try:
        with pd.ExcelWriter(
            output_file,
            engine="openpyxl",
        ) as writer:
            data_entry.to_excel(
                writer,
                sheet_name="DataEntry",
                index=False,
            )

            if settings.get(
                "create_address_debug",
                True,
            ):
                address_debug.to_excel(
                    writer,
                    sheet_name="AddressDebug",
                    index=False,
                )

            if settings.get(
                "create_unmatched_sheet",
                True,
            ):
                unmatched.to_excel(
                    writer,
                    sheet_name="UnmatchedAddresses",
                    index=False,
                )

            if settings.get(
                "create_validation_report",
                True,
            ):
                validation_report.to_excel(
                    writer,
                    sheet_name="ValidationReport",
                    index=False,
                )

            for page_number in sorted(
                additional_dx_pages.keys()
            ):
                additional_dx_pages[
                    page_number
                ].to_excel(
                    writer,
                    sheet_name=(
                        f"AdditionalDX_Page"
                        f"{page_number}"
                    ),
                    index=False,
                )

            auto_fit = settings.get(
                "auto_fit_columns",
                True,
            )

            freeze_header = settings.get(
                "freeze_header_row",
                True,
            )

            if auto_fit or freeze_header:
                for worksheet in writer.sheets.values():
                    if auto_fit:
                        for column_cells in worksheet.columns:
                            max_length = max(
                                (
                                    len(str(cell.value))
                                    if cell.value is not None
                                    else 0
                                )
                                for cell in column_cells
                            )

                            column_letter = (
                                column_cells[0].column_letter
                            )

                            worksheet.column_dimensions[
                                column_letter
                            ].width = min(
                                max(
                                    max_length + 2,
                                    12,
                                ),
                                50,
                            )

                    if freeze_header:
                        worksheet.freeze_panes = "A2"

            if (
                settings.get(
                    "highlight_validation",
                    True,
                )
                and "ValidationReport"
                in writer.sheets
            ):
                worksheet = writer.sheets[
                    "ValidationReport"
                ]

                red_fill = PatternFill(
                    start_color="FFC7CE",
                    end_color="FFC7CE",
                    fill_type="solid",
                )

                yellow_fill = PatternFill(
                    start_color="FFEB9C",
                    end_color="FFEB9C",
                    fill_type="solid",
                )

                blue_fill = PatternFill(
                    start_color="BDD7EE",
                    end_color="BDD7EE",
                    fill_type="solid",
                )

                for cell in worksheet[1]:
                    cell.font = Font(bold=True)

                severity_column = None

                for cell in worksheet[1]:
                    if cell.value == "Severity":
                        severity_column = cell.column
                        break

                if severity_column:
                    for row in worksheet.iter_rows(
                        min_row=2
                    ):
                        severity = row[
                            severity_column - 1
                        ].value

                        if severity == "Error":
                            fill = red_fill
                        elif severity == "Warning":
                            fill = yellow_fill
                        elif severity == "Info":
                            fill = blue_fill
                        else:
                            fill = None

                        if fill:
                            for cell in row:
                                cell.fill = fill

    except PermissionError as error:
        raise PermissionError(
            f"Unable to write {output_file}. "
            "Close the workbook in Excel and try again."
        ) from error

    print()
    print("=" * 60)
    print("Build Complete")
    print("=" * 60)
    print(f"Output File: {output_file}")
    print(f"Patients: {len(data_entry)}")
    print(
        "Address Matches: "
        f"{len(data_entry) - len(unmatched)}"
    )
    print(
        f"Unmatched Addresses: {len(unmatched)}"
    )
    print(
        f"Validation Issues: {len(validation_report)}"
    )
    print(
        "Additional DX Sheets: "
        f"{len(additional_dx_pages)}"
    )
    print("=" * 60)

    # The GUI and automation runner need this path.
    return output_file