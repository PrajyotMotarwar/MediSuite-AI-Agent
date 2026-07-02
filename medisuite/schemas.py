from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


RiskLevel = Literal["low", "moderate", "high", "critical"]
UrgencyLevel = Literal["routine", "soon", "urgent", "emergency"]


class SymptomRequest(BaseModel):
    symptoms: str = Field(min_length=2, max_length=4000)
    age: int | None = Field(default=None, ge=0, le=130)
    sex: str | None = None
    duration: str | None = None
    medical_history: list[str] = []


class SymptomResponse(BaseModel):
    possible_conditions: list[dict[str, Any]]
    risk_level: RiskLevel
    warnings: list[str]
    recommendation: str
    seek_care: bool
    emergency: bool
    disclaimer: str


class DoctorRequest(BaseModel):
    symptoms: str
    conditions: list[str] = []
    risk_level: RiskLevel = "low"


class MedicineRequest(BaseModel):
    medicine: str = Field(min_length=2, max_length=200)
    patient_medications: list[str] = []


class DietRequest(BaseModel):
    conditions: list[str]
    preference: Literal["vegetarian", "non-vegetarian", "vegan"] = "vegetarian"
    allergies: list[str] = []
    goals: list[str] = []


class ChatRequest(BaseModel):
    session_id: str = "default"
    message: str = Field(min_length=1, max_length=8000)


class ClaimValidationRequest(BaseModel):
    patient_name: str = ""
    payer: str = ""
    diagnosis_codes: list[str] = []
    procedure_codes: list[str] = []
    claim_amount: float = Field(default=0, ge=0)
    provider_npi: str = ""
    service_date: str = ""
    member_id: str = ""
    clinical_notes: str = ""


class AppointmentCreate(BaseModel):
    patient_name: str
    doctor_name: str
    specialty: str
    appointment_at: datetime
    reason: str = ""
    reminder_minutes: int = Field(default=60, ge=0, le=10080)


class AppointmentUpdate(BaseModel):
    appointment_at: datetime | None = None
    doctor_name: str | None = None
    specialty: str | None = None
    reason: str | None = None
    reminder_minutes: int | None = Field(default=None, ge=0, le=10080)


class AppointmentResponse(AppointmentCreate):
    id: int
    status: str
    created_at: str
    updated_at: str


class OrchestrationRequest(BaseModel):
    symptoms: str
    age: int | None = None
    conditions: list[str] = []
    medications: list[str] = []
    diet_preference: Literal["vegetarian", "non-vegetarian", "vegan"] = "vegetarian"
