from dataclasses import dataclass


@dataclass
class Procedure:
    cpt: str
    charge: str
    pointer: str