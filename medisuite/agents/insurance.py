from __future__ import annotations

import re

from medisuite.agents.base import HealthcareAgent


class InsuranceAgent(HealthcareAgent):
    name = "insurance"

    def run(self, payload: dict) -> dict:
        errors = []
        missing = []
        required = {
            "patient_name": "Patient name",
            "payer": "Payer",
            "diagnosis_codes": "Diagnosis code",
            "procedure_codes": "Procedure code",
            "provider_npi": "Provider NPI",
            "service_date": "Service date",
            "member_id": "Member ID",
        }
        for field, label in required.items():
            if not payload.get(field):
                missing.append(label)
        for code in payload.get("diagnosis_codes", []):
            if not re.fullmatch(r"[A-TV-Z][0-9][0-9AB](?:\.[0-9A-TV-Z]{1,4})?", code.upper()):
                errors.append(f"Diagnosis code '{code}' does not match a common ICD-10-CM format.")
        for code in payload.get("procedure_codes", []):
            if not re.fullmatch(r"(?:[0-9]{5}|[A-Z][0-9]{4})", code.upper()):
                errors.append(f"Procedure code '{code}' does not match a common CPT/HCPCS format.")
        probability = min(0.95, 0.08 + len(missing) * 0.1 + len(errors) * 0.12)
        return {
            "valid": not missing and not errors,
            "missing_information": missing,
            "coding_errors": errors,
            "rejection_probability": round(probability, 2),
            "risk_level": "high" if probability >= 0.6 else "moderate" if probability >= 0.3 else "low",
            "suggested_corrections": [
                *[f"Provide {item}." for item in missing],
                *["Verify codes against current payer and coding rules." for _ in errors[:1]],
            ],
            "disclaimer": "This is a pre-submission screening, not a payer coverage determination.",
        }
