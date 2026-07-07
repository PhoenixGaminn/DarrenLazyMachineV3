import pandas as pd


def find_duplicate_items(items):
    seen = set()
    duplicates = []

    for item in items:
        if item in seen and item not in duplicates:
            duplicates.append(item)
        seen.add(item)

    return duplicates


def validate_record(
    full_name,
    insured_id,
    cpt_list,
    dx_codes,
    provider_npi,
    address_info,
    raw_row=None,
):
    issues = []

    duplicate_cpts = find_duplicate_items(cpt_list)
    duplicate_dx = find_duplicate_items(dx_codes)

    if duplicate_cpts:
        issues.append({
            "InsuredID": insured_id,
            "Name": full_name,
            "Issue": "Duplicate CPT codes",
            "Details": "; ".join(duplicate_cpts),
            "Severity": "Warning",
        })

    if duplicate_dx:
        issues.append({
            "InsuredID": insured_id,
            "Name": full_name,
            "Issue": "Duplicate DX codes",
            "Details": "; ".join(duplicate_dx),
            "Severity": "Warning",
        })

    if not cpt_list:
        issues.append({
            "InsuredID": insured_id,
            "Name": full_name,
            "Issue": "No CPT codes found",
            "Details": "",
            "Severity": "Warning",
        })

    if not dx_codes:
        issues.append({
            "InsuredID": insured_id,
            "Name": full_name,
            "Issue": "No DX codes found",
            "Details": "",
            "Severity": "Warning",
        })

    if not address_info.get("Address", ""):
        issues.append({
            "InsuredID": insured_id,
            "Name": full_name,
            "Issue": "Missing address",
            "Details": "",
            "Severity": "Error",
        })

    if not provider_npi:
        issues.append({
            "InsuredID": insured_id,
            "Name": full_name,
            "Issue": "Provider NPI not found",
            "Details": "",
            "Severity": "Error",
        })

    return issues


def build_validation_report(validation_rows):
    return pd.DataFrame(validation_rows)