from automation import locators


class BlankClaimPage:
    def __init__(self, page):
        self.page = page

    # -----------------------------
    # Generic helpers
    # -----------------------------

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
        self.fill_by_test_id(
            locators.INSURED_ID,
            member_id,
        )

    def fill_last_name(self, last_name):
        self.fill_by_test_id(
            locators.PATIENT_LAST_NAME,
            last_name,
        )

    def fill_first_name(self, first_name):
        self.fill_by_test_id(
            locators.PATIENT_FIRST_NAME,
            first_name,
        )

    def fill_middle_initial(self, middle_initial):
        self.fill_by_locator(
            locators.PATIENT_MIDDLE_INITIAL,
            middle_initial,
        )

    def fill_dob(self, dob):
        dob_box = self.page.get_by_role(
            "textbox",
            name=locators.PATIENT_DOB_LABEL,
        )

        dob_box.fill(str(dob))
        dob_box.press("Enter")

    def fill_address(self, address):
        self.fill_by_test_id(
            locators.PATIENT_ADDRESS,
            address,
        )

    def fill_city(self, city):
        self.fill_by_test_id(
            locators.PATIENT_CITY,
            city,
        )

    def fill_zip(self, zip_code):
        self.fill_by_test_id(
            locators.PATIENT_ZIP,
            zip_code,
        )

    def fill_insurance_plan_name(self, insurance_name):
        self.fill_by_test_id(
            locators.INSURANCE_PLAN_NAME,
            insurance_name,
        )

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
        self.page.locator(
            locators.RELATIONSHIP_SELF
        ).click()

        self.page.locator(
            locators.EMPLOYMENT_RELATED_NO
        ).click()

        self.page.locator(
            locators.AUTO_ACCIDENT_NO
        ).click()

        self.page.locator(
            locators.OTHER_ACCIDENT_NO
        ).click()

        self.page.locator(
            locators.OTHER_HEALTH_PLAN_NO
        ).click()

        self.page.locator(
            locators.OUTSIDE_LAB_NO
        ).click()

        self.page.locator(
            locators.INSURED_SIGNATURE_NO
        ).click()

        self.page.locator(
            locators.PATIENT_SIGNATURE_NO
        ).click()

        self.page.locator(
            locators.STATE_DROPDOWN
        ).click()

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
        self.page.locator(
            locators.REFERRING_PROVIDER_ID_TYPE
        ).click()

        self.page.get_by_role(
            "option",
            name=locators.REFERRING_PROVIDER_ID_TYPE_VALUE,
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
    # Diagnosis Codes - Box 21
    # -----------------------------

    def fill_diagnoses(self, diagnoses):
        for index, diagnosis in enumerate(diagnoses):
            if index >= len(locators.DX_FIELDS):
                break

            if not diagnosis:
                continue

            self.fill_by_test_id(
                locators.DX_FIELDS[index],
                diagnosis,
            )

    # -----------------------------
    # CPT / Procedure Lines
    # -----------------------------

    def get_line_item(self, index):
        return self.page.locator(
            "sc-claim-line-item"
        ).nth(index)

    def ensure_cpt_line_exists(self, index):
        lines = self.page.locator("sc-claim-line-item")
        max_attempts = 15
        attempts = 0

        while lines.count() <= index:
            if attempts >= max_attempts:
                raise RuntimeError(
                    f"Unable to create CPT line {index + 1}. "
                    f"Current line count: {lines.count()}"
                )

            current_count = lines.count()

            add_line_button = self.page.get_by_role(
                "button",
                name="Add line Items",
                exact=True,
            )

            add_line_button.wait_for(
                state="visible",
                timeout=10000,
            )

            add_line_button.click()

            self.page.wait_for_timeout(500)

            new_count = lines.count()

            if new_count <= current_count:
                raise RuntimeError(
                    "The Add line Items button was clicked, "
                    "but no new CPT line appeared."
                )

            attempts += 1

            while lines.count() <= index:
                self.page.get_by_role(
                    "button",
                    name="Add line Items",
                ).click()

                self.page.wait_for_timeout(500)

    def fill_dos_from(self, index, dos):
        line = self.get_line_item(index)

        dos_input = line.locator(
            "input[placeholder='MM/DD/YYYY']"
        ).first

        dos_input.dblclick()
        dos_input.press("Control+A")
        dos_input.type(str(dos))
        dos_input.press("Tab")

    def fill_cpt_line(
        self,
        index,
        dos,
        cpt,
        pointer,
        charge,
        rendering_npi,
        modifier_a,
        units,
        place_of_service,
    ):
        self.ensure_cpt_line_exists(index)

        line = self.get_line_item(index)

        self.fill_dos_from(
            index,
            dos,
        )

        line.get_by_test_id(
            "claims-button-placeOfService"
        ).fill(str(place_of_service))

        self.page.locator(
            f'[id="lineItems.{index}.cptCode"]'
        ).fill(str(cpt))

        if modifier_a:
            line.get_by_test_id(
                "claims-button-modifierA"
            ).fill(str(modifier_a))

        self.page.locator(
            f"#lineItems{index}diagnosisCodePointer"
        ).fill(str(pointer))

        self.page.locator(
            f'[id="lineItems.{index}.dosChrg"]'
        ).fill(str(charge))

        self.page.locator(
            f'[id="lineItems.{index}.units"]'
        ).fill(str(units))

        self.page.locator(
            f"#lineItems{index}renderingPhysicianNpi"
        ).fill(str(rendering_npi))
        npi_input = self.page.locator(
    f"#lineItems{index}renderingPhysicianNpi"
)
        npi_input.fill(str(rendering_npi))

        # Remove focus so Office Ally finishes processing the NPI.
        npi_input.press("Tab")
        self.page.wait_for_timeout(500)

        # Close any Entity Type/autocomplete panel left open.
        self.page.keyboard.press("Escape")

    def fill_cpt_lines(self, patient, claim_defaults):
        for index, procedure in enumerate(
            patient.procedures
        ):
            self.fill_cpt_line(
                index=index,
                dos=patient.dos_from,
                cpt=procedure.cpt,
                pointer=procedure.pointer,
                charge=procedure.charge,
                rendering_npi=patient.provider_npi,
                modifier_a=claim_defaults["modifier_a"],
                units=claim_defaults["units"],
                place_of_service=claim_defaults[
                    "place_of_service"
                ],
            )
    def fill_payer(self, payer):

        if payer.get("payer_name"):
            self.fill_by_test_id(
                locators.PAYER_NAME,
                payer["payer_name"],
            )

        if payer.get("payer_id_address"):
            self.fill_by_test_id(
                locators.PAYER_ID_ADDRESS,
                payer["payer_id_address"],
            )

        if payer.get("address_line_2"):
            self.fill_by_test_id(
                locators.PAYER_ADDRESS_LINE_2,
                payer["address_line_2"],
            )

        if payer.get("city"):
            self.fill_by_locator(
                locators.PAYER_CITY,
                payer["city"],
            )

        if payer.get("zip"):
            self.fill_by_test_id(
                locators.PAYER_ZIP,
                payer["zip"],
            )
    def fill_payer(self, payer):
        self.fill_by_test_id(
            locators.PAYER_NAME,
            payer["payer_name"],
        )

        self.fill_by_test_id(
            locators.PAYER_ID_ADDRESS,
            payer["payer_id_address"],
        )

        self.fill_by_test_id(
            locators.PAYER_ADDRESS_LINE_2,
            payer.get("address_line_2", ""),
        )

        self.fill_by_locator(
            locators.PAYER_CITY,
            payer["city"],
        )

        self.fill_by_test_id(
            locators.PAYER_ZIP,
            payer["zip"],
        )
    # -----------------------------
    # Facility
    # -----------------------------

    def fill_facility(self, facility):
        if facility.get("name"):
            self.fill_by_test_id(
                locators.FACILITY_NAME,
                facility["name"],
            )

        if facility.get("address"):
            self.fill_by_locator(
                locators.FACILITY_ADDRESS,
                facility["address"],
            )

        if facility.get("city"):
            self.fill_by_locator(
                locators.FACILITY_CITY,
                facility["city"],
            )

        if facility.get("state"):
            self.page.locator(
                locators.FACILITY_STATE_DROPDOWN
            ).click()

            self.page.get_by_text(
                facility["state"],
                exact=True,
            ).click()

        if facility.get("zip"):
            self.fill_by_test_id(
                locators.FACILITY_ZIP,
                facility["zip"],
            )

        if facility.get("npi"):
            self.fill_by_test_id(
                locators.FACILITY_NPI,
                facility["npi"],
            )

    # -----------------------------
    # Billing Provider
    # -----------------------------

    def fill_billing_provider(self, billing):
        if billing.get("entity_type"):
            self.page.locator(
                locators.BILLING_ENTITY_TYPE
            ).click()

            self.page.get_by_role(
                "option",
                name="Organization",
            ).click()

        if billing.get("organization_name"):
            self.fill_by_test_id(
                locators.BILLING_ORGANIZATION_NAME,
                billing["organization_name"],
            )

        if billing.get("specialty_taxonomy"):
            self.fill_by_test_id(
                locators.BILLING_SPECIALTY_TAXONOMY,
                billing["specialty_taxonomy"],
            )

        if billing.get("address"):
            self.fill_by_test_id(
                locators.BILLING_ADDRESS,
                billing["address"],
            )

        if billing.get("city"):
            self.fill_by_test_id(
                locators.BILLING_CITY,
                billing["city"],
            )

        if billing.get("state"):
            self.page.locator(
                locators.BILLING_STATE_DROPDOWN
            ).click()

            self.page.get_by_text(
                billing["state"],
                exact=True,
            ).click()

        if billing.get("zip"):
            self.fill_by_test_id(
                locators.BILLING_ZIP,
                billing["zip"],
            )

        if billing.get("phone"):
            self.fill_by_test_id(
                locators.BILLING_PHONE,
                billing["phone"],
            )

        if billing.get("npi"):
            self.fill_by_test_id(
                locators.BILLING_NPI,
                billing["npi"],
            )

        if billing.get("federal_tax_id"):
            self.fill_by_test_id(
                locators.BILLING_TAX_ID,
                billing["federal_tax_id"],
            )

        if billing.get("federal_tax_id_type") == "EIN":
            self.page.locator(
                locators.BILLING_TAX_ID_EIN
            ).click()

        if billing.get("billing_group_number"):
            self.fill_by_test_id(
                locators.BILLING_GROUP_NUMBER,
                billing["billing_group_number"],
            )

        if billing.get("billing_group_qualifier"):
            self.page.locator(
                locators.BILLING_GROUP_QUALIFIER_DROPDOWN
            ).click()

        self.page.get_by_role(
            "option",
            name=billing["billing_group_qualifier"],
        ).click()

    # -----------------------------
    # Payment / Assignment
    # -----------------------------

    def fill_payment_fields(self, claim_defaults):
        if claim_defaults.get("accept_assignment") == "No":
            self.page.locator(
                locators.ACCEPT_ASSIGNMENT_NO
            ).click()

        amount_paid = claim_defaults.get("amount_paid")

        if amount_paid != "":
            self.fill_by_locator(
                locators.AMOUNT_PAID,
                amount_paid,
            )