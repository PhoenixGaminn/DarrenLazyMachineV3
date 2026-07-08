from automation import locators


class BlankClaimPage:
    def __init__(self, page):
        self.page = page

    def fill_by_test_id(self, test_id, value):
        if value is None:
            value = ""

        self.page.get_by_test_id(test_id).fill(str(value))

    def fill_by_locator(self, selector, value):
        if value is None:
            value = ""

        self.page.locator(selector).fill(str(value))

    # -----------------------------
    # Patient Information
    # -----------------------------

    def fill_member_id(self, member_id):
        self.fill_by_test_id(locators.INSURED_ID, member_id)

    def fill_last_name(self, last_name):
        self.fill_by_test_id(locators.PATIENT_LAST_NAME, last_name)

    def fill_first_name(self, first_name):
        self.fill_by_test_id(locators.PATIENT_FIRST_NAME, first_name)

    def fill_middle_initial(self, middle_initial):
        self.fill_by_locator(locators.PATIENT_MIDDLE_INITIAL, middle_initial)

    def fill_dob(self, dob):
        dob_box = self.page.get_by_role(
            "textbox",
            name=locators.PATIENT_DOB_LABEL,
        )

        dob_box.fill(str(dob))
        dob_box.press("Enter")

    def fill_address(self, address):
        self.fill_by_test_id(locators.PATIENT_ADDRESS, address)

    def fill_city(self, city):
        self.fill_by_test_id(locators.PATIENT_CITY, city)

    def fill_zip(self, zip_code):
        self.fill_by_test_id(locators.PATIENT_ZIP, zip_code)

    def fill_patient(self, patient):
        self.fill_member_id(patient.insured_id)
        self.fill_last_name(patient.last_name)
        self.fill_first_name(patient.first_name)
        self.fill_middle_initial(patient.middle_initial)
        self.fill_dob(patient.dob)
        self.fill_address(patient.address)
        self.fill_city(patient.city)
        self.fill_zip(patient.zip_code)
        self.fill_insurance_plan_name(patient.insurance_name)

    # -----------------------------
    # Static Header Fields
    # -----------------------------

    def fill_static_header_fields(self):
        self.page.locator(locators.RELATIONSHIP_SELF).click()

        self.page.locator(locators.EMPLOYMENT_RELATED_NO).click()
        self.page.locator(locators.AUTO_ACCIDENT_NO).click()
        self.page.locator(locators.OTHER_ACCIDENT_NO).click()
        self.page.locator(locators.OTHER_HEALTH_PLAN_NO).click()
        self.page.locator(locators.OUTSIDE_LAB_NO).click()
        self.page.locator(locators.INSURED_SIGNATURE_NO).click()
        self.page.locator(locators.PATIENT_SIGNATURE_NO).click()

        self.page.locator(locators.STATE_DROPDOWN).click()
        self.page.get_by_role(
            "option",
            name=locators.STATE_VALUE,
        ).click()

        self.page.get_by_role(
            "button",
            name=locators.COPY_FROM_PATIENT_BUTTON,
        ).click()

    # -----------------------------
    # Referring Provider - Box 17
    # -----------------------------

    def fill_referring_provider(self):
        self.page.locator("#mat-select-4").click()

        self.page.get_by_role(
            "option",
            name="State License Number",
        ).click()

        self.fill_by_locator(
            locators.REFERRING_PROVIDER_LICENSE,
            "A97986",
        )

        self.page.get_by_role(
            "textbox",
            name=locators.REFERRING_PROVIDER_NPI,
        ).fill("1275743932")

    # -----------------------------
    # Insurance Plan Name
    # -----------------------------

    def fill_insurance_plan_name(self, insurance_name):
        self.fill_by_test_id(
            locators.INSURANCE_PLAN_NAME,
            insurance_name,
    )
        # -----------------------------
# DOS Testing
# -----------------------------

    def fill_dos_from_test(self):

        dos = self.page.locator("#mat-input-152")

        dos.dblclick()
        dos.press("Control+A")
        dos.type("07/08/2026")
        dos.press("Tab")
   