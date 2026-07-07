import re
import pandas as pd


def format_date(value):
    if pd.isna(value) or value == "":
        return ""

    dt = pd.to_datetime(value, errors="coerce")

    if pd.isna(dt):
        return str(value)

    return dt.strftime("%m/%d/%Y")


def clean_member_id(value):
    if pd.isna(value):
        return ""

    text = str(value).strip()

    if re.fullmatch(r"\d+(\.\d+)?E[+-]?\d+", text, re.IGNORECASE):
        try:
            text = str(int(float(text)))
        except Exception:
            pass

    text = text.upper()

    for item in ["MEMBER ID", "MEMBERID", "ID:", "ID"]:
        text = text.replace(item, "")

    text = re.sub(r"[^A-Z0-9]", "", text)

    return text


def member_id_match_key(value):
    cleaned = clean_member_id(value)

    if cleaned.isdigit():
        return cleaned.lstrip("0")

    return cleaned


def normalize_name(value):
    if pd.isna(value):
        return ""

    text = str(value).upper().strip()
    text = re.sub(r"[^A-Z ]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text


def make_name_key(first, last):
    return f"{normalize_name(first)}|{normalize_name(last)}"


def split_name(value):
    if pd.isna(value):
        return "", "", ""

    parts = str(value).strip().split()

    first = parts[0] if len(parts) >= 1 else ""
    last = parts[-1] if len(parts) >= 2 else ""
    middle = ""

    if len(parts) >= 3 and len(parts[1]) == 1:
        middle = parts[1]

    return first, middle, last