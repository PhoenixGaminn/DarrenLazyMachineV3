# Patient Information
INSURED_ID = "claims-button-insuredId"
PATIENT_LAST_NAME = "claims-button-Last Name*insuredId"
PATIENT_FIRST_NAME = "claims-button-First Name*insuredId"
PATIENT_MIDDLE_INITIAL = '[id="patient.middleInitial"]'
PATIENT_DOB_LABEL = "DATE OF BIRTH*"
PATIENT_ADDRESS = "claims-button-No. Street*patientAddress"
PATIENT_CITY = "claims-button-City*insuredId"
PATIENT_ZIP = "claims-button-Zip Code*insuredId"
# Static Header Fields
RELATIONSHIP_SELF = "#pntRelToInsrd0S > .mdc-form-field > .mdc-radio > .mat-mdc-radio-touch-target"

EMPLOYMENT_RELATED_NO = "#pntCondFrmEmpl1false > .mdc-form-field > .mdc-radio > .mat-mdc-radio-touch-target"
AUTO_ACCIDENT_NO = "#pntCondFrmAuto1false > .mdc-form-field > .mdc-radio > .mat-mdc-radio-touch-target"
OTHER_ACCIDENT_NO = "#pntCondFrmOtr1false > .mdc-form-field > .mdc-radio > .mat-mdc-radio-touch-target"
OTHER_HEALTH_PLAN_NO = "#insuredHas2ndHealthPlan1false > .mdc-form-field > .mdc-radio > .mat-mdc-radio-touch-target"
OUTSIDE_LAB_NO = "#outsideLab1false > .mdc-form-field > .mdc-radio > .mat-mdc-radio-touch-target"
INSURED_SIGNATURE_NO = "#insuredSig1false > .mdc-form-field > .mdc-radio > .mat-mdc-radio-touch-target"
PATIENT_SIGNATURE_NO = "#pSigOnFile1false > .mdc-form-field > .mdc-radio > .mat-mdc-radio-touch-target"

STATE_DROPDOWN = "#mat-input-12"
STATE_VALUE = "California"

COPY_FROM_PATIENT_BUTTON = "Copy From Patient"
# Referring Provider - Box 17
REFERRING_PROVIDER_ID_TYPE = "#mat-select-4"
REFERRING_PROVIDER_ID_TYPE_VALUE = "State License Number"

REFERRING_PROVIDER_LICENSE = '[id="referPhysician.id"]'
REFERRING_PROVIDER_NPI = "17B. NPI"
# Insurance
INSURANCE_PLAN_NAME = "claims-button-D. Insurance plan nameinsuredId"
# =========================
# Diagnosis Fields (Box 21)
# =========================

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

# CPT / Claim Line 1
LINE_ITEM_1_TEXT = "1 FROMTO$"

PLACE_OF_SERVICE = "claims-button-placeOfService"
MODIFIER_A = "claims-button-modifierA"
MODIFIER_B = "claims-button-modifierB"
MODIFIER_C = "claims-button-modifierC"
MODIFIER_D = "claims-button-modifierD"

DIAGNOSIS_POINTER_1 = "#lineItems0diagnosisCodePointer"
RENDERING_NPI_1 = "#lineItems0renderingPhysicianNpi"