from __future__ import annotations

import json
from datetime import datetime, timedelta
from typing import Any

from medisuite.database import connection


class AppointmentRepository:
    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        with connection() as db:
            cursor = db.execute(
                """
                INSERT INTO appointments (
                    patient_name, doctor_name, specialty, appointment_at,
                    reason, reminder_minutes
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    payload["patient_name"],
                    payload["doctor_name"],
                    payload["specialty"],
                    payload["appointment_at"],
                    payload.get("reason", ""),
                    payload.get("reminder_minutes", 60),
                ),
            )
            row = db.execute(
                "SELECT * FROM appointments WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
            return dict(row)

    def list(self) -> list[dict[str, Any]]:
        with connection() as db:
            rows = db.execute(
                "SELECT * FROM appointments ORDER BY appointment_at"
            ).fetchall()
            return [dict(row) for row in rows]

    def due_reminders(self, now: datetime | None = None) -> list[dict[str, Any]]:
        current = now or datetime.now().astimezone()
        reminders = []
        for appointment in self.list():
            if appointment["status"] != "booked":
                continue
            appointment_at = datetime.fromisoformat(appointment["appointment_at"])
            if appointment_at.tzinfo is None:
                appointment_at = appointment_at.replace(tzinfo=current.tzinfo)
            reminder_at = appointment_at - timedelta(
                minutes=appointment["reminder_minutes"]
            )
            if reminder_at <= current <= appointment_at:
                appointment["reminder_at"] = reminder_at.isoformat()
                reminders.append(appointment)
        return reminders

    def get(self, appointment_id: int) -> dict[str, Any] | None:
        with connection() as db:
            row = db.execute(
                "SELECT * FROM appointments WHERE id = ?", (appointment_id,)
            ).fetchone()
            return dict(row) if row else None

    def update(self, appointment_id: int, payload: dict[str, Any]) -> dict[str, Any] | None:
        allowed = {
            "appointment_at",
            "doctor_name",
            "specialty",
            "reason",
            "reminder_minutes",
            "status",
        }
        values = {key: value for key, value in payload.items() if key in allowed}
        if not values:
            return self.get(appointment_id)
        assignments = ", ".join(f"{key} = ?" for key in values)
        with connection() as db:
            db.execute(
                f"UPDATE appointments SET {assignments}, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (*values.values(), appointment_id),
            )
            row = db.execute(
                "SELECT * FROM appointments WHERE id = ?", (appointment_id,)
            ).fetchone()
            return dict(row) if row else None


class ChatRepository:
    def add(self, session_id: str, role: str, content: str) -> None:
        with connection() as db:
            db.execute(
                "INSERT INTO chat_messages (session_id, role, content) VALUES (?, ?, ?)",
                (session_id, role, content),
            )

    def history(self, session_id: str, limit: int = 30) -> list[dict[str, str]]:
        with connection() as db:
            rows = db.execute(
                """
                SELECT role, content, created_at FROM chat_messages
                WHERE session_id = ? ORDER BY id DESC LIMIT ?
                """,
                (session_id, limit),
            ).fetchall()
            return [dict(row) for row in reversed(rows)]


class AnalysisRepository:
    def save(self, analysis_type: str, inputs: Any, result: Any) -> int:
        with connection() as db:
            cursor = db.execute(
                """
                INSERT INTO health_analyses (analysis_type, input_json, result_json)
                VALUES (?, ?, ?)
                """,
                (analysis_type, json.dumps(inputs), json.dumps(result)),
            )
            return int(cursor.lastrowid)
