from automation import locators


class ClaimHomePage:
    def __init__(self, page):
        self.page = page

    def create_blank_claim(self):
        print("Hovering Create Professional CMS-1500...")

        professional_card = self.page.get_by_test_id(
            locators.CREATE_PROFESSIONAL_CARD
        )

        professional_card.hover()

        blank_claim_button = self.page.get_by_test_id(
            locators.CREATE_BLANK_CLAIM
        )

        blank_claim_button.wait_for(
            state="visible",
            timeout=10000,
        )

        print("Clicking Create Blank Claim...")

        blank_claim_button.click()

        self.page.wait_for_timeout(1000)

        print("Blank claim opened.")

    def save_draft(self):
        print("Saving claim as draft...")

        save_button = self.page.get_by_role(
            "button",
            name="Save Draft",
            exact=True,
        )

        save_button.wait_for(
            state="visible",
            timeout=10000,
        )

        save_button.click()

        self.page.wait_for_timeout(1500)

        print("Draft saved.")