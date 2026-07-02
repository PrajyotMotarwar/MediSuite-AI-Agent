from __future__ import annotations

import re

from medisuite.agents.base import HealthcareAgent


class PrescriptionAgent(HealthcareAgent):
    name = "prescription"

    def run(self, text: str) -> dict:
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        medicines = []
        pattern = re.compile(
            r"(?P<name>[A-Za-z][A-Za-z0-9 -]{2,40})\s+"
            r"(?P<dose>\d+(?:\.\d+)?\s*(?:mg|mcg|g|ml))"
            r"(?:.*?(?P<frequency>once daily|twice daily|three times daily|"
            r"od|bd|bid|tds|tid|qhs|as needed))?"
            r"(?:.*?(?P<duration>\d+\s*(?:day|days|week|weeks|month|months)))?",
            re.IGNORECASE,
        )
        for line in lines:
            match = pattern.search(line)
            if match:
                medicines.append(
                    {
                        "medicine": match.group("name").strip(),
                        "dosage": match.group("dose"),
                        "frequency": match.group("frequency") or "Not clearly detected",
                        "duration": match.group("duration") or "Not clearly detected",
                        "source_line": line,
                    }
                )
        fallback = {
            "medicines": medicines,
            "raw_text": text,
            "warnings": [
                "OCR can misread medicine names and doses. Verify every item against the original prescription."
            ],
            "ai_enhanced": False,
        }
        return self.enrich(
            prompt=(
                "Extract prescription medicines as JSON with medicines containing medicine, "
                "dosage, frequency, duration, and source_line. Do not infer unreadable values."
            ),
            payload={"prescription_text": text[:10000]},
            fallback=fallback,
        )
