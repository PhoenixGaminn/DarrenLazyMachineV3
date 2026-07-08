from pathlib import Path
import pandas as pd

from automation.models.patient import Patient


class PatientRepository:
    def __init__(self, file_name="Test_Claims.xlsx", sheet_name="DataEntry"):
        root = Path(__file__).resolve().parents[2]
        self.file = root / "output" / file_name
        self.sheet_name = sheet_name
        self.patients = []
        self.load()

    def clean(self, value):
        if value is None:
            return ""
        return str(value).strip()

    def load(self):
        df = pd.read_excel(self.file, sheet_name=self.sheet_name, dtype=str).fillna("")
        df.columns = df.columns.str.strip()

        for _, row in df.iterrows():
            patient = Patient(
                insured_id=self.clean(row.get("InsuredID")),
                last_name=self.clean(row.get("LastName")),
                first_name=self.clean(row.get("FirstName")),
                middle_initial=self.clean(row.get("MiddleInitial")),
                dob=self.clean(row.get("DOB")).replace("/", ""),
                address=self.clean(row.get("Address")),
                city=self.clean(row.get("City")),
                zip_code=self.clean(row.get("Zip")),
                insurance_name=self.clean(row.get("InsuranceName")),
            )

            self.patients.append(patient)

    def first(self):
        return self.patients[0]

    def all(self):
        return self.patients