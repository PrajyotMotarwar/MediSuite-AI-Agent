from __future__ import annotations

from medisuite.agents.base import HealthcareAgent
from medisuite.repositories import ChatRepository


class ChatAssistantAgent(HealthcareAgent):
    name = "chat"

    def __init__(self, llm, repository: ChatRepository | None = None) -> None:
        super().__init__(llm)
        self.repository = repository or ChatRepository()

    def run(self, session_id: str, message: str) -> dict:
        self.repository.add(session_id, "user", message)
        history = self.repository.history(session_id)
        if self.llm.available:
            try:
                answer = self.llm.generate(
                    [{"role": item["role"], "content": item["content"]} for item in history],
                    system_prompt=(
                        "You are MediSuite's health information assistant. Give clear educational "
                        "information about health, medicines, reports, appointments, and insurance. "
                        "Do not diagnose or prescribe. Direct emergencies to local emergency services."
                    ),
                )
            except Exception:
                answer = self._fallback(message)
        else:
            answer = self._fallback(message)
        self.repository.add(session_id, "assistant", answer)
        return {"session_id": session_id, "answer": answer, "history": self.repository.history(session_id)}

    @staticmethod
    def _fallback(message: str) -> str:
        lowered = message.lower()
        if "insurance" in lowered or "claim" in lowered:
            return "I can help screen a claim for missing fields and coding-format issues. Open Insurance Validation and enter the claim details."
        if "medicine" in lowered or "tablet" in lowered:
            return "Use Medicine Information for uses, precautions, and interaction screening. Verify doses with a pharmacist or prescriber."
        if "report" in lowered or "blood" in lowered:
            return "Upload the report in Blood Report Analysis. The result should be reviewed with the ordering clinician."
        return "I can help with symptoms, medicines, reports, diet, insurance, and appointments. For severe or rapidly worsening symptoms, seek urgent medical care."
