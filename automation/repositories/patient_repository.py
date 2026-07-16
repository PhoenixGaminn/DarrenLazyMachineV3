from pathlib import Path

import pandas as pd

from automation.models.patient import Patient
from automation.models.procedure import Procedure


class PatientRepository:
    def __init__(
        self,
        file_name="Test_Claims.xlsx",
        sheet_name="DataEntry",
    ):
        project_root = Path(__file__).resolve().parents[2]

        supplied_path = Path(file_name)

        if supplied_path.is_absolute():
            self.file = supplied_path
        else:
            self.file = project_root / "output" / supplied_path

        self.sheet_name = sheet_name
        self.patients = []

        self.load()

    @staticmethod
    def clean(value):
        if value is None or pd.isna(value):
            return ""

        return str(value).strip()

    @staticmethod
    def format_date_for_office_ally(value):
        """
        Converts dates such as 07/08/2026 into 07082026.
        """

        cleaned = PatientRepository.clean(value)

        if not cleaned:
            return ""

        return (
            cleaned
            .replace("/", "")
            .replace("-", "")
            .replace(".", "")
        )

    def build_dx_codes(self, row):
        dx_codes = []

        for number in range(1, 13):
            value = self.clean(
                row.get(f"DX{number}")
            )

            if value:
                dx_codes.append(value)

        return dx_codes

    def build_procedures(self, row):
        procedures = []

        cpt_columns = [
            column
            for column in row.index
            if str(column).startswith("CPT")
            and str(column)[3:].isdigit()
        ]

        cpt_columns.sort(
            key=lambda column: int(
                str(column)[3:]
            )
        )

        for cpt_column in cpt_columns:
            number = int(
                str(cpt_column)[3:]
            )

            cpt = self.clean(
                row.get(cpt_column)
            )

            if not cpt:
                continue

            procedures.append(
                Procedure(
                    cpt=cpt,
                    charge=self.clean(
                        row.get(f"Charge{number}")
                    ),
                    pointer=self.clean(
                        row.get(f"Pointer{number}")
                    ),
                )
            )

        return procedures

    def load(self):
        if not self.file.exists():
            raise FileNotFoundError(
                f"Patient workbook was not found: {self.file}"
            )

        df = pd.read_excel(
            self.file,
            sheet_name=self.sheet_name,
            dtype=str,
            engine="openpyxl",
        ).fillna("")

        df.columns = df.columns.str.strip()

        for _, row in df.iterrows():
            insured_id = self.clean(
                row.get("InsuredID")
            )

            # Skip completely empty rows.
            if not insured_id:
                continue

            patient = Patient(
                insured_id=insured_id,
                last_name=self.clean(
                    row.get("LastName")
                ),
                first_name=self.clean(
                    row.get("FirstName")
                ),
                middle_initial=self.clean(
                    row.get("MiddleInitial")
                ),
                dob=self.format_date_for_office_ally(
                    row.get("DOB")
                ),
                address=self.clean(
                    row.get("Address")
                ),
                city=self.clean(
                    row.get("City")
                ),
                zip_code=self.clean(
                    row.get("Zip")
                ),
                insurance_name=self.clean(
                    row.get("InsuranceName")
                ),
                provider=self.clean(
                    row.get("Provider")
                ),
                provider_npi=self.clean(
                    row.get("ProviderNPI")
                ),
                dos_from=self.format_date_for_office_ally(
                    row.get("DOSFrom")
                ),
                dos_to=self.format_date_for_office_ally(
                    row.get("DOSTo")
                ),
                dx_codes=self.build_dx_codes(row),
                procedures=self.build_procedures(row),
            )

            self.patients.append(patient)

        # After all main DataEntry patients are loaded,
        # append DX13+ from the Additional DX sheets.
        self.load_additional_dx_sheets()

    def load_additional_dx_sheets(self):
        patients_by_id = {
            patient.insured_id: patient
            for patient in self.patients
        }

        # Use a context manager so Windows releases the
        # workbook immediately after the sheets are read.
        with pd.ExcelFile(
            self.file,
            engine="openpyxl",
        ) as excel_file:
            additional_dx_sheets = [
                sheet_name
                for sheet_name in excel_file.sheet_names
                if "additional" in sheet_name.lower()
                and "dx" in sheet_name.lower()
            ]

            for sheet_name in additional_dx_sheets:
                df = pd.read_excel(
                    excel_file,
                    sheet_name=sheet_name,
                    dtype=str,
                ).fillna("")

                df.columns = df.columns.str.strip()

                dx_columns = [
                    column
                    for column in df.columns
                    if column.startswith("DX")
                    and column[2:].isdigit()
                ]

                dx_columns.sort(
                    key=lambda column: int(column[2:])
                )

                for _, row in df.iterrows():
                    insured_id = self.clean(
                        row.get("InsuredID")
                    )

                    patient = patients_by_id.get(
                        insured_id
                    )

                    if patient is None:
                        continue

                    for column in dx_columns:
                        diagnosis = self.clean(
                            row.get(column)
                        )

                        if diagnosis:
                            patient.dx_codes.append(
                                diagnosis
                            )

    def first(self):
        if not self.patients:
            raise ValueError(
                "No patient records were found "
                "in the DataEntry sheet."
            )

        return self.patients[0]

    def all(self):
        return self.patients

    def count(self):
        return len(self.patients)