class ClaimPreflightValidator:
    REQUIRED_FIELDS = {
        "insured_id": "Insured ID",
        "last_name": "Last name",
        "first_name": "First name",
        "dob": "DOB",
        "address": "Address",
        "city": "City",
        "zip_code": "ZIP",
        "insurance_name": "Insurance name",
        "provider_npi": "Provider NPI",
    }

    def validate_patient(self, patient, patient_number):
        errors = []

        for attribute, display_name in self.REQUIRED_FIELDS.items():
            value = getattr(patient, attribute, "")

            if not value or not str(value).strip():
                errors.append(
                    f"Missing required field: {display_name}"
                )

        if not patient.dx_codes:
            errors.append("No diagnosis codes")

        if not patient.procedures:
            errors.append("No CPT procedures")

        return {
            "patient_number": patient_number,
            "insured_id": patient.insured_id,
            "name": f"{patient.last_name}, {patient.first_name}",
            "errors": errors,
            "is_valid": not errors,
        }

    def validate_all(self, patients, start_index=0):
        return [
            self.validate_patient(
                patient,
                patient_number=index,
            )
            for index, patient in enumerate(
                patients,
                start=start_index + 1,
            )
        ]