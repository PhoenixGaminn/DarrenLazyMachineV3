from automation.browser import get_officeally_page
from automation import locators


def main():
    playwright, browser, page = get_officeally_page()

    try:
        print("Hovering Create Professional CMS-1500...")

        page.get_by_test_id(
            locators.CREATE_PROFESSIONAL_CARD
        ).hover()

        page.wait_for_timeout(1500)

        print("\nButtons after hover:\n")

        buttons = page.locator("button").all()

        for i, button in enumerate(buttons):
            try:
                print(i)
                print("Text:", button.inner_text(timeout=1000))
                print("data-testid:", button.get_attribute("data-testid"))
                print()
            except Exception:
                pass

        input("Press Enter to exit...")

    finally:
        browser.close()
        playwright.stop()


if __name__ == "__main__":
    main()