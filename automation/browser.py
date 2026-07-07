from playwright.sync_api import sync_playwright


CDP_URL = "http://127.0.0.1:9222"


def get_officeally_page():
    playwright = sync_playwright().start()
    browser = playwright.chromium.connect_over_cdp(CDP_URL)

    for context in browser.contexts:
        for page in context.pages:
            url = page.url.lower()

            if "officeally" in url or "cms" in url:
                page.bring_to_front()
                return playwright, browser, page

    browser.close()
    playwright.stop()

    raise RuntimeError(
        "Office Ally page not found. Open Edge in debug mode and log in first."
    )