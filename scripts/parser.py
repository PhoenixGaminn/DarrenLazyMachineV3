import pandas as pd

from scripts.config_loader import (
    load_fee_schedule,
    load_providers,
    normalize_provider_name,
)

from scripts.validators import (
    validate_record,
    build_validation_report,
)

from scripts.patient_utils import (
    format_date,
    clean_member_id,
    member_id_match_key,
    make_name_key,
    split_name,
)

from scripts.address_matcher import build_address_lookup

from scripts.cpt_utils import (
    get_cpt_list,
    get_charge_for_cpt,
)

from scripts.dx_utils import (
    get_dx_codes,
    get_dx_pointer,
)

def is_blank_row(row):
    for value in row:
        if pd.notna(value) and str(value).strip() != "":
            return False
    return True

def build_data_entry(raw_data, address_raw):
    fee_schedule = load_fee_schedule()
    providers = load_providers()

    address_lookup, name_lookup, address_debug = build_address_lookup(address_raw)

    output_rows = []
    unmatched = []
    additional_dx_pages = {}
    validation_rows = []

    for _, row in raw_data.iterrows():

        if is_blank_row(row):
            continue

        full_name = row.iloc[0]
        dob = format_date(row.iloc[1])
        dos = format_date(row.iloc[2])

        insured_id_original = clean_member_id(row.iloc[3])
        insured_id_key = member_id_match_key(insured_id_original)

        insurance = row.iloc[6]

        provider = ""
        provider_npi = ""

        if len(row) > 5:
            provider = "" if pd.isna(row.iloc[5]) else str(row.iloc[5]).strip()
            provider_key = normalize_provider_name(provider)
            provider_npi = providers.get(provider_key, {}).get("NPI", "")

        first, middle, last = split_name(full_name)
        name_key = make_name_key(first, last)

        address_info = address_lookup.get(insured_id_key)
        match_method = "Member ID"

        if address_info is None:
            address_info = name_lookup.get(name_key)
            match_method = "Name fallback"

        if address_info is None:
            address_info = {"Address": "", "City": "", "Zip": ""}
            match_method = "No match"

            unmatched.append({
                "InsuredID": insured_id_original,
                "Lookup Key": insured_id_key,
                "Name": full_name,
                "Name Key": name_key,
                "Reason": "No matching member ID or name found in AddressRaw",
            })

        cpt_list = get_cpt_list(row)
        cpt_raw = "; ".join(cpt_list)

        dx_codes = get_dx_codes(row)
        pointer = get_dx_pointer(dx_codes)

        validation_rows.extend(
            validate_record(
                full_name=full_name,
                insured_id=insured_id_original,
                cpt_list=cpt_list,
                dx_codes=dx_codes,
                provider_npi=provider_npi,
                address_info=address_info,
                raw_row=row,
            )
        )

        output_record = {
            "InsuredID": insured_id_original,
            "LastName": last,
            "FirstName": first,
            "MiddleInitial": middle,
            "DOB": dob,
            "Address": address_info.get("Address", ""),
            "City": address_info.get("City", ""),
            "Zip": address_info.get("Zip", ""),
            "InsuranceName": insurance,
            "Provider": provider,
            "ProviderNPI": provider_npi,
            "DOSFrom": dos,
            "DOSTo": dos,
            "CPT_Raw": cpt_raw,
            "AddressMatchMethod": match_method,
        }

        # Create at least 12 CPT columns, but allow more
        # when the patient has more than 12 CPT codes.
        cpt_column_count = max(
            12,
            len(cpt_list),
        )

        for i in range(cpt_column_count):
            column_number = i + 1

            if i < len(cpt_list):
                cpt = cpt_list[i]

                output_record[
                    f"CPT{column_number}"
                ] = cpt

                output_record[
                    f"Charge{column_number}"
                ] = get_charge_for_cpt(
                    cpt,
                    column_number,
                    fee_schedule,
                )

                output_record[
                    f"Pointer{column_number}"
                ] = pointer

            else:
                output_record[
                    f"CPT{column_number}"
                ] = ""

                output_record[
                    f"Charge{column_number}"
                ] = ""

                output_record[
                    f"Pointer{column_number}"
                ] = ""

        # DX1 through DX12 remain on the initial claim.
        for i in range(12):
            output_record[f"DX{i + 1}"] = (
                dx_codes[i]
                if i < len(dx_codes)
                else ""
            )

        # DX13 and above go to continuation claim sheets.
        if len(dx_codes) > 12:
            extra_dx_codes = dx_codes[12:]

            for page_index, start in enumerate(
                range(
                    0,
                    len(extra_dx_codes),
                    12,
                ),
                start=1,
            ):
                page_dx_codes = extra_dx_codes[
                    start:start + 12
                ]

                if page_index not in additional_dx_pages:
                    additional_dx_pages[
                        page_index
                    ] = []

                extra_record = {
                    "InsuredID": insured_id_original,
                    "LastName": last,
                    "FirstName": first,
                    "DOB": dob,
                    "DOSFrom": dos,
                    "DOSTo": dos,
                    "DX_Count": len(dx_codes),
                }

                base_dx_number = (
                    12 * page_index + 1
                )

                for i in range(12):
                    dx_number = (
                        base_dx_number + i
                    )

                    extra_record[
                        f"DX{dx_number}"
                    ] = (
                        page_dx_codes[i]
                        if i < len(page_dx_codes)
                        else ""
                    )

                additional_dx_pages[
                    page_index
                ].append(extra_record)

        # IMPORTANT:
        # This must be outside every CPT and DX loop.
        # It runs exactly once per raw patient row.
        output_rows.append(output_record)

    data_entry = pd.DataFrame(output_rows)
    address_debug_df = pd.DataFrame(address_debug)
    unmatched_df = pd.DataFrame(unmatched)

    additional_dx_dfs = {
        page_index: pd.DataFrame(rows)
        for page_index, rows in additional_dx_pages.items()
    }

    validation_report_df = build_validation_report(validation_rows)

    return (
        data_entry,
        address_debug_df,
        unmatched_df,
        additional_dx_dfs,
        validation_report_df,
    )