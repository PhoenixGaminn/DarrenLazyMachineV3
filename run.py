from scripts.excel_reader import choose_excel_file, read_workbook
from scripts.parser import build_data_entry
from scripts.excel_writer import save_output


def main():
    file_path = choose_excel_file()
    raw_data, address_raw = read_workbook(file_path)

    data_entry, address_debug, unmatched, additional_dx_pages, validation_report = build_data_entry(
        raw_data,
        address_raw,
    )

    save_output(
        file_path,
        data_entry,
        address_debug,
        unmatched,
        additional_dx_pages,
        validation_report,
    )


if __name__ == "__main__":
    main()