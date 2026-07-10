from automation.repositories.patient_repository import PatientRepository


def main():
    repo = PatientRepository("Test_Claims.xlsx")
    patient = repo.first()

    print()
    print(f"Loaded {repo.count()} patient(s)")
    print()

    print("Patient:")
    print(patient.last_name, patient.first_name)

    print()
    print("DOS:")
    print(patient.dos_from)

    print()
    print("Provider NPI:")
    print(patient.provider_npi)

    print()
    print("Diagnoses:")

    for index, diagnosis in enumerate(patient.dx_codes, start=1):
        print(f"DX{index}: {diagnosis}")

    print()
    print("Procedures:")

    for index, procedure in enumerate(patient.procedures, start=1):
        print(
            f"Line {index}: "
            f"CPT={procedure.cpt}, "
            f"Charge={procedure.charge}, "
            f"Pointer={procedure.pointer}, "
            f"Units={procedure.units}, "
            f"Modifier={procedure.modifier}"
        )


if __name__ == "__main__":
    main()