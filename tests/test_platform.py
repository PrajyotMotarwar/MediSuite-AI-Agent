from pathlib import Path
from datetime import datetime, timedelta

from medisuite.agents.orchestrator import HealthcareOrchestrator
from medisuite.ai.providers import UnavailableLLMClient
from medisuite.database import initialize_database
from medisuite.repositories import AppointmentRepository
from medisuite.services.clinical_rules import detect_emergency


def orchestrator():
    return HealthcareOrchestrator(UnavailableLLMClient())


def test_emergency_detection_is_rule_first():
    result = detect_emergency("Sudden chest pain and severe shortness of breath")
    assert result["emergency"] is True
    assert result["risk_level"] == "critical"


def test_symptom_agent_returns_safe_fallback():
    result = orchestrator().symptom.run({"symptoms": "fever and cough for two days"})
    assert result["risk_level"] in {"low", "moderate", "high", "critical"}
    assert result["possible_conditions"]
    assert result["disclaimer"]


def test_doctor_recommendation():
    result = orchestrator().doctor.run(
        {"symptoms": "persistent skin rash", "conditions": [], "risk_level": "moderate"}
    )
    assert result["recommendations"][0]["specialty"] == "Dermatologist"
    assert result["recommendations"][0]["urgency"] == "soon"


def test_claim_validation_detects_missing_information():
    result = orchestrator().insurance.run(
        {
            "patient_name": "",
            "payer": "",
            "diagnosis_codes": ["not-a-code"],
            "procedure_codes": [],
            "claim_amount": 100,
            "provider_npi": "",
            "service_date": "",
            "member_id": "",
        }
    )
    assert result["valid"] is False
    assert result["rejection_probability"] > 0.3


def test_report_analysis_detects_abnormal_value():
    result = orchestrator().report.run("Glucose: 180 mg/dL\nHemoglobin: 14 g/dL")
    statuses = {item["marker"]: item["status"] for item in result["findings"]}
    assert statuses["Glucose"] == "high"
    assert statuses["Hemoglobin"] == "normal"


def test_database_initialization(tmp_path: Path):
    database = tmp_path / "test.db"
    initialize_database(database)
    assert database.exists()


def test_comprehensive_orchestration_combines_agents():
    result = orchestrator().comprehensive_assessment(
        {
            "symptoms": "persistent skin rash",
            "age": 30,
            "conditions": ["hypertension"],
            "medications": ["ibuprofen"],
            "diet_preference": "vegetarian",
        }
    )
    assert result["symptom_assessment"]["possible_conditions"]
    assert result["doctor_recommendations"]
    assert result["diet"]["foods_to_eat"]
    assert result["medicines"]


def test_due_reminders_are_calculated(monkeypatch):
    repository = AppointmentRepository()
    now = datetime.now().astimezone()
    monkeypatch.setattr(
        repository,
        "list",
        lambda: [
            {
                "id": 1,
                "patient_name": "Test Patient",
                "doctor_name": "Dr Test",
                "specialty": "Primary Care",
                "appointment_at": (now + timedelta(minutes=30)).isoformat(),
                "reason": "Follow-up",
                "status": "booked",
                "reminder_minutes": 60,
            }
        ],
    )
    reminders = repository.due_reminders(now)
    assert len(reminders) == 1
    assert reminders[0]["reminder_at"]
