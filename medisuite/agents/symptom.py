from __future__ import annotations

from medisuite.agents.base import HealthcareAgent
from medisuite.agents.emergency import EmergencyAgent
from medisuite.services.clinical_rules import infer_conditions


class SymptomAgent(HealthcareAgent):
    name = "symptom"
    disclaimer = (
        "This screening is educational and is not a diagnosis. A licensed clinician "
        "must assess persistent, severe, or worsening symptoms."
    )

    def run(self, payload: dict) -> dict:
        symptoms = payload["symptoms"]
        emergency = EmergencyAgent(self.llm).run(symptoms)
        conditions = infer_conditions(symptoms)
        fallback = {
            "possible_conditions": conditions,
            "risk_level": "critical" if emergency["emergency"] else max(
                (item["risk"] for item in conditions),
                key=["low", "moderate", "high", "critical"].index,
            ),
            "warnings": emergency["alerts"],
            "recommendation": emergency["action"]
            if emergency["emergency"]
            else "Arrange routine care if symptoms persist, and seek earlier care if they worsen.",
            "seek_care": emergency["emergency"]
            or any(item["risk"] in {"moderate", "high"} for item in conditions),
            "emergency": emergency["emergency"],
            "disclaimer": self.disclaimer,
            "ai_enhanced": False,
        }
        if emergency["emergency"]:
            return fallback
        return self.enrich(
            prompt=(
                "You are a cautious symptom-screening assistant. Return possible_conditions "
                "(condition, reason, likelihood, risk), risk_level, warnings, recommendation, "
                "and seek_care. Never claim a diagnosis. Never reduce the supplied risk level."
            ),
            payload=payload,
            fallback=fallback,
        )
