from automation.browser import get_officeally_page
from automation.pages.claim_home_page import ClaimHomePage


def main():
    playwright, browser, page = get_officeally_page()

    try:
        print("Attached to Office Ally.")
        print("Title:", page.title())
        print("URL:", page.url)

        claim_home = ClaimHomePage(page)
        claim_home.create_blank_claim()
       
        input("Blank claim opened. Press Enter to finish...")

    finally:
        browser.close()
        playwright.stop()


if __name__ == "__main__":
    main()