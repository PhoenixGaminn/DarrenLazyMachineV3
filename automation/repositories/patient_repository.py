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
        root = Path(__file__).resolve().parents[2]

        self.file = root / "output" / file_name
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
            value = self.clean(row.get(f"DX{number}"))

            if value:
                dx_codes.append(value)

        return dx_codes

    def build_procedures(self, row):
        procedures = []

        for number in range(1, 13):
            cpt = self.clean(row.get(f"CPT{number}"))

            if not cpt:
                continue

            procedures.append(
                Procedure(
                    cpt=cpt,
                    charge=self.clean(row.get(f"Charge{number}")),
                    pointer=self.clean(row.get(f"Pointer{number}")),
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
        ).fillna("")

        df.columns = df.columns.str.strip()

        for _, row in df.iterrows():
            insured_id = self.clean(row.get("InsuredID"))

            # Skip completely empty output rows.
            if not insured_id:
                continue

            patient = Patient(
                insured_id=insured_id,
                last_name=self.clean(row.get("LastName")),
                first_name=self.clean(row.get("FirstName")),
                middle_initial=self.clean(row.get("MiddleInitial")),
                dob=self.format_date_for_office_ally(row.get("DOB")),
                address=self.clean(row.get("Address")),
                city=self.clean(row.get("City")),
                zip_code=self.clean(row.get("Zip")),
                insurance_name=self.clean(row.get("InsuranceName")),
                provider=self.clean(row.get("Provider")),
                provider_npi=self.clean(row.get("ProviderNPI")),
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

    def first(self):
        if not self.patients:
            raise ValueError(
                "No patient records were found in the DataEntry sheet."
            )

        return self.patients[0]

    def all(self):
        return self.patients

    def count(self):
        return len(self.patients)