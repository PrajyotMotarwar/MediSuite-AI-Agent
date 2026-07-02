from __future__ import annotations

from typing import Any

from medisuite.repositories import AppointmentRepository


class AppointmentService:
    def __init__(self, repository: AppointmentRepository | None = None) -> None:
        self.repository = repository or AppointmentRepository()

    def book(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self.repository.create(payload)

    def list(self) -> list[dict[str, Any]]:
        return self.repository.list()

    def due_reminders(self) -> list[dict[str, Any]]:
        return self.repository.due_reminders()

    def reschedule(self, appointment_id: int, payload: dict[str, Any]) -> dict[str, Any] | None:
        return self.repository.update(appointment_id, payload)

    def cancel(self, appointment_id: int) -> dict[str, Any] | None:
        return self.repository.update(appointment_id, {"status": "cancelled"})
