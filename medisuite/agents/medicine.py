from __future__ import annotations

from medisuite.agents.base import HealthcareAgent


MEDICINES = {
    "paracetamol": {
        "generic_name": "Acetaminophen (paracetamol)",
        "uses": ["Pain relief", "Fever reduction"],
        "dosage": "Use only the labeled or clinician-prescribed dose. Total daily limits vary by patient.",
        "side_effects": ["Nausea", "Rash", "Liver injury with excessive dosing"],
        "precautions": ["Liver disease", "Heavy alcohol use", "Duplicate combination products"],
        "interactions": ["Warfarin with repeated use", "Other acetaminophen-containing products"],
    },
    "ibuprofen": {
        "generic_name": "Ibuprofen",
        "uses": ["Pain", "Inflammation", "Fever"],
        "dosage": "Use the lowest effective labeled or prescribed dose with food.",
        "side_effects": ["Stomach upset", "Ulcer or bleeding", "Kidney injury", "Raised blood pressure"],
        "precautions": ["Ulcer history", "Kidney disease", "Pregnancy", "Heart disease"],
        "interactions": ["Anticoagulants", "Other NSAIDs", "ACE inhibitors", "Diuretics"],
    },
    "metformin": {
        "generic_name": "Metformin",
        "uses": ["Type 2 diabetes"],
        "dosage": "Dose is individualized and normally taken with meals as prescribed.",
        "side_effects": ["Nausea", "Diarrhea", "Vitamin B12 reduction"],
        "precautions": ["Kidney impairment", "Severe acute illness", "Contrast imaging"],
        "interactions": ["Alcohol excess", "Iodinated contrast", "Some glucose-lowering medicines"],
    },
    "amoxicillin": {
        "generic_name": "Amoxicillin",
        "uses": ["Susceptible bacterial infections"],
        "dosage": "Prescription-only; dose and duration depend on infection and kidney function.",
        "side_effects": ["Diarrhea", "Nausea", "Rash", "Allergic reaction"],
        "precautions": ["Penicillin allergy", "Kidney impairment", "Infectious mononucleosis"],
        "interactions": ["Warfarin", "Methotrexate", "Allopurinol"],
    },
}


class MedicineAgent(HealthcareAgent):
    name = "medicine"

    def run(self, payload: dict) -> dict:
        query = payload["medicine"].strip().lower()
        medicine = next(
            (value for key, value in MEDICINES.items() if key in query),
            None,
        )
        fallback = {
            "medicine": payload["medicine"],
            "found_in_local_database": bool(medicine),
            "information": medicine
            or {
                "generic_name": payload["medicine"],
                "uses": [],
                "dosage": "Ask a pharmacist or prescribing clinician for patient-specific dosing.",
                "side_effects": [],
                "precautions": ["Verify the exact medicine name and formulation"],
                "interactions": [],
            },
            "interaction_warnings": [],
            "disclaimer": "Do not start, stop, or change a medicine without professional advice.",
            "ai_enhanced": False,
        }
        return self.enrich(
            prompt=(
                "Provide conservative medicine information as JSON. Preserve the disclaimer. "
                "Do not prescribe or provide individualized dosing. Include uses, general dosage "
                "guidance, side_effects, precautions, interactions, and interaction_warnings."
            ),
            payload=payload,
            fallback=fallback,
        )
