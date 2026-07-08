import re
import pandas as pd

from scripts.patient_utils import (
    clean_member_id,
    member_id_match_key,
    make_name_key,
)

def is_blank_row(row):
    for value in row:
        if pd.notna(value) and str(value).strip() != "":
            return False
    return True

def extract_member_id_from_address(value):
    if pd.isna(value):
        return ""

    insurance_words = {
        "IEHP", "MOLINA", "HCLA", "LA", "CARE", "LACARE",
        "MOLDSNP", "THEHWC", "BLUE", "SHIELD", "ANTHEM",
        "AETNA", "UNITED", "HEALTH", "SCAN", "BRAND", "BS65"
    }

    candidates = []

    for part in str(value).upper().split():
        cleaned = clean_member_id(part)

        if not cleaned:
            continue

        if cleaned in insurance_words:
            continue

        if len(cleaned) < 5:
            continue

        if not any(ch.isdigit() for ch in cleaned):
            continue

        candidates.append(cleaned)

    if not candidates:
        return ""

    return max(candidates, key=len)


def split_address(value):
    if pd.isna(value):
        return "", "", ""

    full = str(value).strip()
    parts = [p.strip() for p in full.split(",")]

    street = parts[0] if len(parts) >= 1 else ""
    city = parts[1] if len(parts) >= 2 else ""

    zip_code = ""

    matches = re.findall(r"\b\d{5}(?:-\d{4})?\b", full)

    if matches:
        zip_code = matches[-1][:5]

    return street, city, zip_code


def build_address_lookup(address_raw):
    address_lookup = {}
    name_lookup = {}
    address_debug = []

    for _, row in address_raw.iterrows():

        if is_blank_row(row):
            continue
        raw_first = row.iloc[0]
        raw_last = row.iloc[1]
        raw_member_field = row.iloc[2]
        raw_full_address = row.iloc[3]

        original_address_id = extract_member_id_from_address(raw_member_field)
        lookup_key = member_id_match_key(original_address_id)

        street, city, zip_code = split_address(raw_full_address)
        name_key = make_name_key(raw_first, raw_last)

        record = {
            "Address": street,
            "City": city,
            "Zip": zip_code,
            "OriginalAddressMemberID": original_address_id,
            "AddressRawName": f"{raw_first} {raw_last}",
        }

        if lookup_key:
            address_lookup[lookup_key] = record

        if name_key and street:
            name_lookup[name_key] = record

        address_debug.append({
            "Raw First": raw_first,
            "Raw Last": raw_last,
            "Lookup Key": lookup_key,
            "Street": street,
            "City": city,
            "Zip": zip_code,
        })

    return address_lookup, name_lookup, address_debug