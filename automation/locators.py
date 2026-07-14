# =====================================================
# Patient Information
# =====================================================

INSURED_ID = "claims-button-insuredId"

PATIENT_LAST_NAME = "claims-button-Last Name*insuredId"
PATIENT_FIRST_NAME = "claims-button-First Name*insuredId"
PATIENT_MIDDLE_INITIAL = '[id="patient.middleInitial"]'

PATIENT_DOB_LABEL = "DATE OF BIRTH*"

PATIENT_ADDRESS = "claims-button-No. Street*patientAddress"
PATIENT_CITY = "claims-button-City*insuredId"
PATIENT_ZIP = "claims-button-Zip Code*insuredId"

INSURANCE_PLAN_NAME = "claims-button-D. Insurance plan nameinsuredId"


# =====================================================
# Static Claim Header
# =====================================================

RELATIONSHIP_SELF = "#pntRelToInsrd0S > .mdc-form-field > .mdc-radio > .mat-mdc-radio-touch-target"

EMPLOYMENT_RELATED_NO = "#pntCondFrmEmpl1false > .mdc-form-field > .mdc-radio > .mat-mdc-radio-touch-target"

AUTO_ACCIDENT_NO = "#pntCondFrmAuto1false > .mdc-form-field > .mdc-radio > .mat-mdc-radio-touch-target"

OTHER_ACCIDENT_NO = "#pntCondFrmOtr1false > .mdc-form-field > .mdc-radio > .mat-mdc-radio-touch-target"

OTHER_HEALTH_PLAN_NO = "#insuredHas2ndHealthPlan1false > .mdc-form-field > .mdc-radio > .mat-mdc-radio-touch-target"

OUTSIDE_LAB_NO = "#outsideLab1false > .mdc-form-field > .mdc-radio > .mat-mdc-radio-touch-target"

INSURED_SIGNATURE_NO = "#insuredSig1false > .mdc-form-field > .mdc-radio > .mat-mdc-radio-touch-target"

PATIENT_SIGNATURE_NO = "#pSigOnFile1false > .mdc-form-field > .mdc-radio > .mat-mdc-radio-touch-target"



STATE_VALUE = "California"

COPY_FROM_PATIENT_BUTTON = "Copy From Patient"


# =====================================================
# Referring Provider
# =====================================================

REFERRING_PROVIDER_ID_TYPE = "#mat-select-4"

REFERRING_PROVIDER_ID_TYPE_VALUE = "State License Number"

REFERRING_PROVIDER_LICENSE = '[id="referPhysician.id"]'

REFERRING_PROVIDER_NPI = "17B. NPI"


# =====================================================
# Diagnosis Codes (Box 21)
# =====================================================

DX_FIELDS = [
    "claims-button-A.*",
    "claims-button-B.",
    "claims-button-C.",
    "claims-button-D.",
    "claims-button-E.",
    "claims-button-F.",
    "claims-button-G.",
    "claims-button-H.",
    "claims-button-I.",
    "claims-button-J.",
    "claims-button-K.",
    "claims-button-L.",
]


# =====================================================
# Claim Line Patterns
# =====================================================

CPT_CODE_PATTERN = 'lineItems.{}.cptCode'

CHARGE_PATTERN = 'lineItems.{}.dosChrg'

UNITS_PATTERN = 'lineItems.{}.units'

POINTER_PATTERN = "#lineItems{}diagnosisCodePointer"

RENDERING_NPI_PATTERN = "#lineItems{}renderingPhysicianNpi"


# =====================================================
# DOS
# =====================================================

DOS_INPUT = "input[placeholder='MM/DD/YYYY']"


# =====================================================
# Buttons
# =====================================================

ADD_LINE_BUTTON = "Add line Items"

# =====================================================
# Payer Information
# =====================================================

PAYER_NAME = "claims-button-Payer Name*"
PAYER_ID_ADDRESS = "claims-button-Payer Id / Address*"
PAYER_ADDRESS_LINE_2 = "claims-button-Address line 2"
PAYER_CITY = '[id="payerInfo.address.city"]'
PAYER_ZIP = "claims-button-zip"

# Temporary only. This Angular ID may change between page loads.
PAYER_STATE_DROPDOWN = "#mat-input-4"

# =====================================================
# Facility Information
# =====================================================

FACILITY_NAME = "claims-button-Facility Name"
FACILITY_ADDRESS = '[id="facility.address.line1"]'
FACILITY_CITY = '[id="facility.address.city"]'
FACILITY_ZIP = "claims-button-Zip CodefacilityZip"
FACILITY_NPI = "claims-button-A. NPIfacilityNpi"

# =====================================================
# Billing Provider
# =====================================================

BILLING_ENTITY_TYPE = "#mat-select-value-5 > .mat-mdc-select-placeholder"

BILLING_ORGANIZATION = "claims-button-Billing Organization Name*"

BILLING_SPECIALTY = "claims-button-Billing Specialty/Taxonomy"

BILLING_ADDRESS = "claims-button-Address*"

BILLING_CITY = "claims-button-City*"


BILLING_ZIP = "claims-button-Zip*"

BILLING_PHONE = "claims-button-PhonePhone"

BILLING_NPI = "claims-button-A. Billing/Group NPI"

BILLING_GROUP_NUMBER = (
    "claims-button-B. Billing/Group NobillingProviderBillingGroup"
)
BILLING_GROUP_QUALIFIER_DROPDOWN = "#mat-select-6"
BILLING_GROUP_QUALIFIER_VALUE = "State License Number"

# Billing Provider
BILLING_ENTITY_TYPE = "#mat-select-value-5 > .mat-mdc-select-placeholder"
BILLING_ENTITY_TYPE_VALUE = "- Organization"

BILLING_ORGANIZATION_NAME = "claims-button-Billing Organization Name*"
BILLING_SPECIALTY_TAXONOMY = "claims-button-Billing Specialty/Taxonomy"
BILLING_ADDRESS = "claims-button-Address*"
BILLING_CITY = "claims-button-City*"
BILLING_STATE_VALUE = "California"
BILLING_ZIP = "claims-button-Zip*"
BILLING_PHONE = "claims-button-PhonePhone"
BILLING_NPI = "claims-button-A. Billing/Group NPI"
BILLING_TAX_ID = "claims-button-Federal Tax I.D. Number*"
BILLING_TAX_ID_EIN = (
    "#hcfaSsnEin1E > .mdc-form-field > "
    ".mdc-radio > .mat-mdc-radio-touch-target"
)

# Payment / Assignment
ACCEPT_ASSIGNMENT_NO = (
    "#acceptSignature1false > .mdc-form-field > "
    ".mdc-radio > .mat-mdc-radio-touch-target"
)
AMOUNT_PAID = "#amountPaid"

# =====================================================
# Claim Home
# =====================================================

CREATE_PROFESSIONAL_CARD = "claim-matcard-claimsCMS-1500"
CREATE_BLANK_CLAIM = "claims-button-ClaimsBlankClaims"