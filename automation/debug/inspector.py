from automation.browser import get_officeally_page


def main():
    playwright, browser, page = get_officeally_page()

    try:
        print("Attached to Office Ally.")
        print("Title:", page.title())
        print("URL:", page.url)
        print()
        print("Opening Playwright Inspector...")
        print("Use Pick Locator, then click the field you want to map.")

        page.pause()

        input("Press Enter when finished...")

    finally:
        browser.close()
        playwright.stop()


if __name__ == "__main__":
    main()