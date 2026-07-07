from automation import locators


class ClaimHomePage:
    def __init__(self, page):
        self.page = page

    def create_blank_claim(self):
        print("Hovering Create Professional CMS-1500")
        self.page.get_by_test_id(
            locators.CREATE_PROFESSIONAL_CARD
        ).hover()

        print("Clicking Create Blank Claim")
        self.page.get_by_test_id(
            locators.CREATE_BLANK_CLAIM
        ).click()

        print("Blank claim opened.")