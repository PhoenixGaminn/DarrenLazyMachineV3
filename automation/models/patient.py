from dataclasses import dataclass


@dataclass
class Patient:
    insured_id: str
    last_name: str
    first_name: str
    middle_initial: str
    dob: str
    address: str
    city: str
    zip_code: str
    insurance_name: str