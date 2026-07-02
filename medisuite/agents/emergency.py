from __future__ import annotations

from medisuite.agents.base import HealthcareAgent
from medisuite.services.clinical_rules import detect_emergency


class EmergencyAgent(HealthcareAgent):
    name = "emergency"

    def run(self, symptoms: str) -> dict:
        return detect_emergency(symptoms)
