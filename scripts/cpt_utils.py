import re


def get_cpt_list(row):
    codes = []

    for value in row:
        if value is None:
            continue

        tokens = re.split(r"[;\s,]+", str(value).upper())

        for token in tokens:
            token = token.strip()

            if re.fullmatch(r"\d{5}", token):
                codes.append(token)

            elif re.fullmatch(r"G\d{4}", token):
                codes.append(token)

            elif re.fullmatch(r"\d{4}F", token):
                codes.append(token)

    return codes


def get_charge_for_cpt(cpt, position, fee_schedule):

    if cpt in fee_schedule:
        return fee_schedule[cpt]

    if position == 1:
        return fee_schedule.get("DEFAULT_FIRST", "325.00")

    return fee_schedule.get("DEFAULT_OTHER", "0.00")