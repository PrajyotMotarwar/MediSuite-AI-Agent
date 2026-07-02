from __future__ import annotations

import re

from medisuite.agents.base import HealthcareAgent


REFERENCE_RANGES = {
    "hemoglobin": (12.0, 17.5, "g/dL"),
    "glucose": (70.0, 99.0, "mg/dL"),
    "hba1c": (4.0, 5.6, "%"),
    "creatinine": (0.6, 1.3, "mg/dL"),
    "platelets": (150.0, 450.0, "10^3/uL"),
    "wbc": (4.0, 11.0, "10^3/uL"),
    "total cholesterol": (0.0, 200.0, "mg/dL"),
}


class ReportAnalysisAgent(HealthcareAgent):
    name = "report_analysis"

    def run(self, text: str) -> dict:
        findings = []
        normalized = text.lower()
        for marker, (low, high, unit) in REFERENCE_RANGES.items():
            match = re.search(
                rf"{re.escape(marker)}[^0-9]{{0,20}}([0-9]+(?:\.[0-9]+)?)",
                normalized,
            )
            if not match:
                continue
            value = float(match.group(1))
            status = "low" if value < low else "high" if value > high else "normal"
            findings.append(
                {
                    "marker": marker.title(),
                    "value": value,
                    "unit": unit,
                    "reference": f"{low}-{high}",
                    "status": status,
                }
            )
        abnormal = [item for item in findings if item["status"] != "normal"]
        risk = "moderate" if abnormal else "low"
        fallback = {
            "summary": f"Detected {len(findings)} supported markers; {len(abnormal)} are outside the general reference range.",
            "risk_level": risk,
            "findings": findings,
            "recommendations": [
                "Review abnormal results with the ordering clinician.",
                "Interpret values using the laboratory's own reference ranges and patient context.",
            ],
            "follow_up_actions": ["Arrange clinical follow-up for abnormal or unexplained values."],
            "ai_enhanced": False,
            "disclaimer": "Reference ranges vary by laboratory, age, sex, pregnancy, and clinical context.",
        }
        return self.enrich(
            prompt=(
                "Analyze the supplied report text conservatively. Return summary, risk_level, "
                "findings, recommendations, and follow_up_actions. Do not diagnose."
            ),
            payload={"report_text": text[:12000], "rule_findings": findings},
            fallback=fallback,
        )
