from __future__ import annotations

import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from medisuite.agents import HealthcareOrchestrator
from medisuite.config import ROOT_DIR, settings
from medisuite.database import initialize_database
from medisuite.repositories import AnalysisRepository
from medisuite.schemas import (
    AppointmentCreate,
    AppointmentUpdate,
    ChatRequest,
    ClaimValidationRequest,
    DietRequest,
    DoctorRequest,
    MedicineRequest,
    OrchestrationRequest,
    SymptomRequest,
    SymptomResponse,
)
from medisuite.services.appointments import AppointmentService
from medisuite.services.ocr import OCRService


app = FastAPI(
    title=settings.app_name,
    version="2.0.0",
    description="Provider-agnostic multi-agent healthcare assistance platform.",
)
orchestrator = HealthcareOrchestrator()
appointments = AppointmentService()
ocr = OCRService()
analyses = AnalysisRepository()
static_dir = ROOT_DIR / "medisuite" / "web"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.on_event("startup")
def startup() -> None:
    initialize_database()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)


@app.get("/", include_in_schema=False)
def dashboard() -> FileResponse:
    return FileResponse(static_dir / "index.html")


@app.get("/api/health")
def health() -> dict:
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": "2.0.0",
        "provider": settings.llm_provider,
        "model": settings.llm_model,
        "llm_available": orchestrator.llm.available,
        "mode": "ai-enhanced" if orchestrator.llm.available else "deterministic-fallback",
    }


@app.post("/api/agents/symptoms", response_model=SymptomResponse)
def symptoms(payload: SymptomRequest) -> dict:
    result = orchestrator.symptom.run(payload.model_dump())
    analyses.save("symptom", payload.model_dump(), result)
    return result


@app.post("/api/agents/emergency")
def emergency(payload: SymptomRequest) -> dict:
    return orchestrator.emergency.run(payload.symptoms)


@app.post("/api/agents/doctors")
def doctors(payload: DoctorRequest) -> dict:
    return orchestrator.doctor.run(payload.model_dump())


@app.post("/api/agents/medicine")
def medicine(payload: MedicineRequest) -> dict:
    return orchestrator.medicine.run(payload.model_dump())


@app.post("/api/agents/diet")
def diet(payload: DietRequest) -> dict:
    return orchestrator.diet.run(payload.model_dump())


@app.post("/api/agents/insurance")
def insurance(payload: ClaimValidationRequest) -> dict:
    result = orchestrator.insurance.run(payload.model_dump())
    analyses.save("insurance", payload.model_dump(), result)
    return result


@app.post("/api/agents/chat")
def chat(payload: ChatRequest) -> dict:
    return orchestrator.chat.run(payload.session_id, payload.message)


@app.get("/api/agents/chat/{session_id}")
def chat_history(session_id: str) -> dict:
    return {
        "session_id": session_id,
        "history": orchestrator.chat.repository.history(session_id),
    }


@app.post("/api/orchestrate")
def orchestrate(payload: OrchestrationRequest) -> dict:
    result = orchestrator.comprehensive_assessment(payload.model_dump())
    analyses.save("comprehensive", payload.model_dump(), result)
    return result


async def _store_upload(upload: UploadFile) -> Path:
    suffix = Path(upload.filename or "").suffix.lower()
    allowed = {".pdf", ".png", ".jpg", ".jpeg", ".webp", ".tiff", ".bmp", ".txt", ".csv"}
    if suffix not in allowed:
        raise HTTPException(status_code=415, detail="Unsupported file type.")
    target = settings.upload_dir / f"{uuid4().hex}{suffix}"
    with target.open("wb") as output:
        shutil.copyfileobj(upload.file, output)
    return target


@app.post("/api/agents/reports")
async def analyze_report(file: UploadFile = File(...)) -> dict:
    path = await _store_upload(file)
    try:
        text = ocr.extract_text(path)
        result = orchestrator.report.run(text)
        analyses.save("blood_report", {"filename": file.filename}, result)
        return result
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    finally:
        path.unlink(missing_ok=True)


@app.post("/api/agents/prescriptions")
async def analyze_prescription(file: UploadFile = File(...)) -> dict:
    path = await _store_upload(file)
    try:
        text = ocr.extract_text(path)
        result = orchestrator.prescription.run(text)
        analyses.save("prescription", {"filename": file.filename}, result)
        return result
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    finally:
        path.unlink(missing_ok=True)


@app.get("/api/appointments")
def list_appointments() -> list[dict]:
    return appointments.list()


@app.get("/api/appointments/reminders")
def appointment_reminders() -> list[dict]:
    return appointments.due_reminders()


@app.post("/api/appointments", status_code=201)
def create_appointment(payload: AppointmentCreate) -> dict:
    values = payload.model_dump()
    values["appointment_at"] = payload.appointment_at.isoformat()
    return appointments.book(values)


@app.patch("/api/appointments/{appointment_id}")
def update_appointment(appointment_id: int, payload: AppointmentUpdate) -> dict:
    values = payload.model_dump(exclude_none=True)
    if payload.appointment_at:
        values["appointment_at"] = payload.appointment_at.isoformat()
    result = appointments.reschedule(appointment_id, values)
    if not result:
        raise HTTPException(status_code=404, detail="Appointment not found.")
    return result


@app.delete("/api/appointments/{appointment_id}")
def cancel_appointment(appointment_id: int) -> dict:
    result = appointments.cancel(appointment_id)
    if not result:
        raise HTTPException(status_code=404, detail="Appointment not found.")
    return result
