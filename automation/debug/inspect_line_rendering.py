from automation.browser import get_officeally_page


def main():
    playwright, browser, page = get_officeally_page()

    try:
        print("=" * 70)
        print("LINE-LEVEL RENDERING PROVIDER INSPECTION")
        print("=" * 70)

        line_items = page.locator("sc-claim-line-item")
        line_count = line_items.count()

        print(f"Claim line containers found: {line_count}")
        print()

        for index in range(line_count):
            line = line_items.nth(index)

            print("=" * 70)
            print(f"CLAIM LINE {index + 1}")
            print("=" * 70)

            print(
                "Entity Type text matches inside line:",
                line.get_by_text(
                    "Entity Type",
                    exact=False,
                ).count(),
            )

            print(
                "Comboboxes inside line:",
                line.locator(
                    '[role="combobox"]'
                ).count(),
            )

            print(
                "Organization fields inside line:",
                line.get_by_test_id(
                    "claims-button-Organization Name *"
                ).count(),
            )

            html = line.evaluate(
                "(element) => element.outerHTML"
            )

            output_file = (
                f"line_item_{index + 1}.html"
            )

            with open(
                output_file,
                "w",
                encoding="utf-8",
            ) as file:
                file.write(html)

            print(f"Saved HTML: {output_file}")
            print()

        input(
            "Inspection complete. Press Enter to finish..."
        )

    finally:
        try:
            playwright.stop()
        except Exception:
            pass


if __name__ == "__main__":
    main()