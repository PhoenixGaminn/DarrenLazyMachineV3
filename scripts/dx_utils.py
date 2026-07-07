import re
import pandas as pd


def get_dx_codes(row):

    codes = []

    for value in row:

        if pd.isna(value):
            continue

        tokens = re.split(r"[;\s,]+", str(value).upper())

        for token in tokens:

            token = token.strip().replace("(", "").replace(")", "")

            if re.fullmatch(r"[A-Z]\d{2}(\.[A-Z0-9]+)?", token):
                codes.append(token)

    return list(dict.fromkeys(codes))


def get_dx_pointer(dx_codes):

    count = min(len(dx_codes), 4)

    if count == 1:
        return "A"

    if count == 2:
        return "AB"

    if count == 3:
        return "ABC"

    if count >= 4:
        return "ABCD"

    return ""