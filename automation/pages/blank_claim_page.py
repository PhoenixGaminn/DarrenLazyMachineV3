from automation import locators
import re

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

        self.select_autocomplete(
            "patient.address.state",
            "California",
        )
        self.select_patient_state("California")

        self.page.get_by_role(
            "button",
            name=locators.COPY_FROM_PATIENT_BUTTON,
        ).click()

        self.page.get_by_role(
            "button",
            name=locators.COPY_FROM_PATIENT_BUTTON,
        ).click()




    # -----------------------------
    # Referring Provider - Box 17
    # -----------------------------

    def fill_referring_provider(self):
        self.page.get_by_role(
            "combobox",
            name="17A.",
        ).click()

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
        if payer.get("state"):
            state_box = (
                self.page.locator(
                    'mat-autocomplete[id="payerInfo.address.state"]'
                )
                .locator(
                    "xpath=preceding::input[@role='combobox'][1]"
                )
            )

            state_box.click()
            state_box.fill(payer["state"])

            self.page.get_by_role(
                "option",
                name=payer["state"],
                exact=True,
            ).click()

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
            state_box = (
                self.page.locator(
                    'mat-autocomplete[id="facility.address.state"]'
                )
                .locator(
                    "xpath=preceding::input[@role='combobox'][1]"
                )
            )

            state_box.click()
            state_box.fill(facility["state"])

            self.page.get_by_role(
                "option",
                name=facility["state"],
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
            billing_entity_type = self.page.get_by_role(
                "combobox",
                name="Entity Type*",
                exact=True,
            )

            billing_entity_type.click()

            self.page.get_by_role(
                "option",
                name="2 - Organization",
                exact=True,
            ).click()

    # keep the rest of your existing billing fields below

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
            state_box = (
                self.page.locator(
                    'mat-autocomplete[id="billingProvider.address.state"]'
                )
                .locator(
                    "xpath=preceding::input[@role='combobox'][1]"
                )
            )

            state_box.click()
            state_box.fill(billing["state"])

            self.page.get_by_role(
                "option",
                name=billing["state"],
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
            self.page.locator("div").filter(
                has_text=re.compile(
                    r"^B\. Billing/Group ID Qual$"
                )
            ).nth(1).click()

            self.page.get_by_role(
                "option",
                name=billing["billing_group_qualifier"],
                exact=True,
            ).click()

        if billing.get("organization_name"):
            self.fill_by_test_id(
                locators.BILLING_ORGANIZATION_NAME,
                billing["organization_name"],
            )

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

    # -----------------------------
    # Continuation Claim
    # -----------------------------

    def fill_continuation_cpt(
        self,
        patient,
        continuation_settings,
        diagnoses,
    ):
        cpt = continuation_settings.get("cpt", "")

        if not cpt:
            raise ValueError(
                "Continuation CPT is blank in settings.json."
            )

        pointer = self.build_diagnosis_pointer(diagnoses)

        self.fill_cpt_line(
            index=0,
            dos=patient.dos_from,
            cpt=cpt,
            pointer=pointer,
            charge=continuation_settings.get(
                "charge",
                "0.00",
            ),
            rendering_npi=patient.provider_npi,
            modifier_a=continuation_settings.get(
                "modifier_a",
                "",
            ),
            units=continuation_settings.get(
                "units",
                "1",
            ),
            place_of_service=continuation_settings.get(
                "place_of_service",
                "02",
            ),
        )

    def fill_continuation_claim(
        self,
        patient,
        payer,
        diagnoses,
        claim_defaults,
    ):
        print("Filling continuation patient information...")
        self.fill_patient(patient)

        print("Filling continuation payer information...")
        self.fill_payer(payer)

        print("Filling continuation header...")
        self.fill_static_header_fields()

        print("Filling continuation referring provider...")
        self.fill_referring_provider()

        print(
            f"Filling continuation diagnoses "
            f"({len(diagnoses)} codes)..."
        )
        self.fill_diagnoses(diagnoses)

        print("Filling continuation CPT line...")
        self.fill_continuation_cpt(
            patient,
            claim_defaults["continuation_page"],
            diagnoses,
        )

        print("Filling continuation facility...")
        self.fill_facility(
            claim_defaults["facility"]
        )

        print("Filling continuation billing provider...")
        self.fill_billing_provider(
            claim_defaults["billing_provider"]
        )

        print("Filling continuation payment fields...")
        self.fill_payment_fields(claim_defaults)

        print("Continuation claim fill completed.")

    def build_diagnosis_pointer(self, diagnoses):
        count = len([dx for dx in diagnoses if dx])

        if count <= 0:
            return ""

        return "ABCD"[:min(count, 4)]

    def select_patient_state(self, state="California"):
        state_box = (
            self.page.locator(
                'mat-autocomplete[id="patient.address.state"]'
            )
            .locator("xpath=..")
            .locator('input[role="combobox"]')
        )

        state_box.click()
        state_box.fill(state)

        self.page.get_by_role(
            "option",
            name=state,
            exact=True,
        ).click()

    def select_autocomplete(self, autocomplete_id, value):
        box = (
            self.page.locator(
                f'mat-autocomplete[id="{autocomplete_id}"]'
            )
            .locator("xpath=preceding::input[@role='combobox'][1]")
        )

        box.click()
        box.fill(value)

        self.page.get_by_role(
            "option",
            name=value,
            exact=True,
        ).click()

    def select_patient_state(self, state="California"):
        state_box = self.page.locator(
            'input[aria-controls="patient.address.state"], '
            'input[aria-owns="patient.address.state"]'
        )

        # Fallback if Office Ally does not expose aria-controls/aria-owns.
        if state_box.count() == 0:
            state_box = (
                self.page.locator(
                    'mat-autocomplete[id="patient.address.state"]'
                )
                .locator(
                    "xpath=preceding::input[@role='combobox'][1]"
                )
            )

        state_box.click()
        state_box.fill(state)

        self.page.get_by_role(
            "option",
            name=state,
            exact=True,
        ).click()

    def save_draft(self):
        print("Saving claim as draft...")

        self.page.get_by_role(
            "button",
            name="Save Draft",
            exact=True,
        ).click()

        self.page.wait_for_timeout(1500)

        print("Draft saved.")