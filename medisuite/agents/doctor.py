from __future__ import annotations

from medisuite.agents.base import HealthcareAgent


SPECIALTY_RULES = {
    "chest": ("Cardiologist", "Chest or cardiovascular symptoms"),
    "heart": ("Cardiologist", "Possible cardiovascular concern"),
    "skin": ("Dermatologist", "Skin-related symptoms"),
    "rash": ("Dermatologist", "Rash or inflammatory skin concern"),
    "headache": ("Neurologist", "Persistent neurological symptoms"),
    "seizure": ("Neurologist", "Neurological event"),
    "joint": ("Orthopedic specialist", "Joint or musculoskeletal symptoms"),
    "bone": ("Orthopedic specialist", "Bone or musculoskeletal symptoms"),
    "stomach": ("Gastroenterologist", "Digestive symptoms"),
    "abdominal": ("Gastroenterologist", "Abdominal symptoms"),
    "kidney": ("Nephrologist", "Kidney or urinary concern"),
    "urine": ("Urologist", "Urinary symptoms"),
    "eye": ("Ophthalmologist", "Vision or eye concern"),
    "ear": ("ENT specialist", "Ear, nose, or throat concern"),
    "breath": ("Pulmonologist", "Respiratory symptoms"),
    "cough": ("Pulmonologist", "Persistent respiratory symptoms"),
}


class DoctorRecommendationAgent(HealthcareAgent):
    name = "doctor_recommendation"

    def run(self, payload: dict) -> dict:
        text = " ".join([payload.get("symptoms", ""), *payload.get("conditions", [])]).lower()
        recommendations = []
        seen = set()
        for keyword, (specialty, reason) in SPECIALTY_RULES.items():
            if keyword in text and specialty not in seen:
                seen.add(specialty)
                recommendations.append(
                    {
                        "specialty": specialty,
                        "reason": reason,
                        "urgency": self._urgency(payload.get("risk_level", "low")),
                    }
                )
        if not recommendations:
            recommendations.append(
                {
                    "specialty": "Primary Care Physician",
                    "reason": "Initial assessment and coordination of further care",
                    "urgency": self._urgency(payload.get("risk_level", "low")),
                }
            )
        return {"recommendations": recommendations}

    @staticmethod
    def _urgency(risk: str) -> str:
        return {
            "low": "routine",
            "moderate": "soon",
            "high": "urgent",
            "critical": "emergency",
        }.get(risk, "routine")
