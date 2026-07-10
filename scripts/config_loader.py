import os
import json
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
CONFIG_DIR = os.path.join(BASE_DIR, "config")


DEFAULT_SETTINGS = {
    "version": "3.0",
    "input_sheet": "RawData",
    "address_sheet": "AddressRaw",
    "input_has_headers": False,
    "output_filename": "Output_DataEntry.xlsx",
    "date_format": "%m/%d/%Y",
    "dx_per_page": 12,
    "cpt_per_page": 12,
    "create_validation_report": True,
    "create_address_debug": True,
    "create_unmatched_sheet": True,
    "auto_fit_columns": True,
    "freeze_header_row": True,
    "highlight_validation": True,

    "claim_defaults": {
        "modifier_a": "95",
        "units": "1",
        "place_of_service": "02",
    },
}


def load_settings():
    path = os.path.join(CONFIG_DIR, "settings.json")

    if not os.path.exists(path):
        return DEFAULT_SETTINGS.copy()

    with open(path, "r", encoding="utf-8") as file:
        user_settings = json.load(file)

    settings = DEFAULT_SETTINGS.copy()
    settings.update(user_settings)

    default_claim_settings = DEFAULT_SETTINGS["claim_defaults"].copy()
    default_claim_settings.update(
        user_settings.get("claim_defaults", {})
    )

    settings["claim_defaults"] = default_claim_settings

    return settings


def normalize_provider_name(value):
    if pd.isna(value):
        return ""

    return " ".join(str(value).strip().upper().split())


def load_fee_schedule():
    path = os.path.join(CONFIG_DIR, "fee_schedule.xlsx")

    if not os.path.exists(path):
        return {
            "DEFAULT_FIRST": "325.00",
            "DEFAULT_OTHER": "0.00",
        }

    df = pd.read_excel(path, engine="openpyxl", dtype=str)
    df.columns = [str(col).strip() for col in df.columns]

    charges = {}

    for _, row in df.iterrows():
        cpt = str(row.get("CPT", "")).strip().upper()
        charge = str(row.get("Charge", "")).strip()

        if cpt:
            charges[cpt] = charge

    return charges


def load_providers():
    path = os.path.join(CONFIG_DIR, "providers.xlsx")

    if not os.path.exists(path):
        return {}

    df = pd.read_excel(path, engine="openpyxl", dtype=str).fillna("")
    df.columns = [str(col).strip() for col in df.columns]

    providers = {}

    for _, row in df.iterrows():
        provider = normalize_provider_name(row.get("Display Name", ""))
        npi = str(row.get("NPI", "")).strip()
        active = str(row.get("Active", "Yes")).strip().upper()

        if provider and active != "NO":
            providers[provider] = {"NPI": npi}

    return providers