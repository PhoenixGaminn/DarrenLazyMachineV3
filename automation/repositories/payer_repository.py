import json
from pathlib import Path


class PayerRepository:
    def __init__(self):
        root = Path(__file__).resolve().parents[2]
        self.file = root / "config" / "payers.json"
        self.payers = self._load()

    def _load(self):
        if not self.file.exists():
            raise FileNotFoundError(
                f"Payer configuration not found: {self.file}"
            )

        with open(self.file, "r", encoding="utf-8") as file:
            return json.load(file)

    def get(self, payer_code):
        payer = self.payers.get(payer_code)

        if payer is None:
            raise KeyError(
                f"Payer '{payer_code}' was not found in payers.json"
            )

        return payer