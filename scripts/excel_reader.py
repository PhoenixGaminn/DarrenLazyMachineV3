import tkinter as tk
from tkinter import filedialog
import pandas as pd

from scripts.config_loader import load_settings


def choose_excel_file():
    root = tk.Tk()
    root.withdraw()

    file_path = filedialog.askopenfilename(
        title="Select Excel file",
        filetypes=[("Excel files", "*.xlsx *.xlsm")]
    )

    if not file_path:
        raise SystemExit("No file selected.")

    return file_path


def read_workbook(file_path):
    settings = load_settings()

    header_setting = 0 if settings.get("input_has_headers", False) else None

    raw_data = pd.read_excel(
        file_path,
        sheet_name=settings.get("input_sheet", "RawData"),
        dtype=str,
        header=header_setting,
    )

    address_raw = pd.read_excel(
        file_path,
        sheet_name=settings.get("address_sheet", "AddressRaw"),
        dtype=str,
        header=header_setting,
    )

    return raw_data, address_raw