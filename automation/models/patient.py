from dataclasses import dataclass, field

from automation.models.procedure import Procedure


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

    provider: str = ""
    provider_npi: str = ""

    dos_from: str = ""
    dos_to: str = ""

    dx_codes: list[str] = field(default_factory=list)
    procedures: list[Procedure] = field(default_factory=list)