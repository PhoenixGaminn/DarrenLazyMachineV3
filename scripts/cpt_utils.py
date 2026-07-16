import re


QUALITY_CODES_REQUIRING_F = {
    "1158",
    "3075",
    "1125",
}





def normalize_cpt_token(token):
    token = str(token).upper().strip()

    if not token:
        return ""

    # Standard 5-digit CPT.
    if re.fullmatch(r"\d{5}", token):
        return token

    # HCPCS code such as G0438.
    if re.fullmatch(r"G\d{4}", token):
        return token

    # Standard quality code such as 1158F.
    if re.fullmatch(r"\d{4}F", token):
        return token

    # Known quality code missing the F.
    if re.fullmatch(r"\d{4}", token):
        if token in QUALITY_CODES_REQUIRING_F:
            return f"{token}F"

    return ""


def get_cpt_list(row):
    codes = []
    seen = set()

    for value in row:
        if value is None:
            continue

        text = str(value).upper()

        # Normalize spaced quality codes:
        # "1158 F" -> "1158F"
        # "3075 F" -> "3075F"
        text = re.sub(
            r"\b(\d{4})\s+F\b",
            r"\1F",
            text,
        )

        tokens = re.split(
            r"[;\s,]+",
            text,
        )

        for token in tokens:
            code = normalize_cpt_token(token)

            if not code:
                continue

            # Prevent duplicate CPTs within the same patient row.
            if code in seen:
                continue

            seen.add(code)
            codes.append(code)

    return codes


def get_charge_for_cpt(
    cpt,
    position,
    fee_schedule,
):
    if cpt in fee_schedule:
        return fee_schedule[cpt]

    if position == 1:
        return fee_schedule.get(
            "DEFAULT_FIRST",
            "325.00",
        )

    return fee_schedule.get(
        "DEFAULT_OTHER",
        "0.00",
    )