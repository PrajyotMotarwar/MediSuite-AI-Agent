from __future__ import annotations

from medisuite.agents.chat import ChatAssistantAgent
from medisuite.agents.diet import DietAgent
from medisuite.agents.doctor import DoctorRecommendationAgent
from medisuite.agents.emergency import EmergencyAgent
from medisuite.agents.insurance import InsuranceAgent
from medisuite.agents.medicine import MedicineAgent
from medisuite.agents.prescription import PrescriptionAgent
from medisuite.agents.report import ReportAnalysisAgent
from medisuite.agents.symptom import SymptomAgent
from medisuite.ai import create_llm_client


class HealthcareOrchestrator:
    def __init__(self, llm=None) -> None:
        self.llm = llm or create_llm_client()
        self.emergency = EmergencyAgent(self.llm)
        self.symptom = SymptomAgent(self.llm)
        self.doctor = DoctorRecommendationAgent(self.llm)
        self.medicine = MedicineAgent(self.llm)
        self.diet = DietAgent(self.llm)
        self.report = ReportAnalysisAgent(self.llm)
        self.prescription = PrescriptionAgent(self.llm)
        self.insurance = InsuranceAgent(self.llm)
        self.chat = ChatAssistantAgent(self.llm)

    def comprehensive_assessment(self, payload: dict) -> dict:
        emergency = self.emergency.run(payload["symptoms"])
        symptoms = self.symptom.run(payload)
        doctors = self.doctor.run(
            {
                "symptoms": payload["symptoms"],
                "conditions": payload.get("conditions", [])
                + [item["condition"] for item in symptoms["possible_conditions"]],
                "risk_level": symptoms["risk_level"],
            }
        )
        diet = self.diet.run(
            {
                "conditions": payload.get("conditions", []),
                "preference": payload.get("diet_preference", "vegetarian"),
                "allergies": [],
                "goals": [],
            }
        )
        medicines = [
            self.medicine.run({"medicine": medicine, "patient_medications": payload.get("medications", [])})
            for medicine in payload.get("medications", [])
        ]
        return {
            "emergency": emergency,
            "symptom_assessment": symptoms,
            "doctor_recommendations": doctors["recommendations"],
            "diet": diet,
            "medicines": medicines,
        }
