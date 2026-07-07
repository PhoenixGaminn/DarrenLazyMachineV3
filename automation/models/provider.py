from dataclasses import dataclass


@dataclass
class Provider:
    active: bool
    provider_id: str
    display_name: str
    npi: str
    credentials: str
    specialty: str
    taxonomy: str
    office: str
    notes: str