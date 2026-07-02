from __future__ import annotations

import re
from typing import Any


EMERGENCY_PATTERNS = {
    "Possible heart attack": [
        r"chest (pain|pressure|tightness)",
        r"(pain|pressure).*(left arm|jaw|back)",
    ],
    "Possible stroke": [
        r"(face|facial) droop",
        r"slurred speech",
        r"one[- ]sided weakness",
        r"sudden.*(confusion|vision loss)",
    ],
    "Severe breathing problem": [
        r"can'?t breathe",
        r"severe shortness of breath",
        r"blue (lips|face)",
        r"choking",
    ],
    "Severe allergic reaction": [
        r"(throat|tongue|face) swelling",
        r"anaphyl",
        r"hives.*(breath|swelling)",
    ],
    "Immediate safety risk": [
        r"suicid",
        r"overdose",
        r"unconscious",
        r"not breathing",
        r"seizure.*(5|five).*minute",
        r"heavy bleeding",
    ],
}

SYMPTOM_CONDITIONS = {
    "fever": ("Viral or bacterial infection", "moderate"),
    "cough": ("Respiratory infection or irritation", "low"),
    "headache": ("Tension headache or migraine", "low"),
    "rash": ("Dermatitis, allergy, or infection", "moderate"),
    "abdominal pain": ("Digestive, urinary, or inflammatory condition", "moderate"),
    "joint pain": ("Musculoskeletal inflammation or injury", "low"),
    "dizziness": ("Dehydration, blood pressure, glucose, or inner-ear issue", "moderate"),
    "fatigue": ("Sleep, infection, anemia, thyroid, or metabolic issue", "low"),
    "vomiting": ("Gastrointestinal infection or irritation", "moderate"),
    "blood in": ("Bleeding requiring clinical assessment", "high"),
}


def detect_emergency(text: str) -> dict[str, Any]:
    normalized = text.lower()
    alerts = []
    matched = []
    for label, patterns in EMERGENCY_PATTERNS.items():
        if any(re.search(pattern, normalized) for pattern in patterns):
            alerts.append(label)
            matched.extend(
                pattern for pattern in patterns if re.search(pattern, normalized)
            )
    emergency = bool(alerts)
    return {
        "emergency": emergency,
        "risk_level": "critical" if emergency else "low",
        "alerts": alerts,
        "matched_signals": matched,
        "action": (
            "Call local emergency services now. Do not drive yourself. "
            "If available, have someone stay with you."
            if emergency
            else "No emergency pattern was detected, but worsening symptoms still require care."
        ),
    }


def infer_conditions(text: str) -> list[dict[str, str]]:
    normalized = text.lower()
    matches = []
    for symptom, (condition, risk) in SYMPTOM_CONDITIONS.items():
        if symptom in normalized:
            matches.append(
                {
                    "condition": condition,
                    "reason": f"Associated with reported {symptom}.",
                    "likelihood": "possible",
                    "risk": risk,
                }
            )
    return matches or [
        {
            "condition": "Undifferentiated symptoms",
            "reason": "The description needs assessment and more clinical context.",
            "likelihood": "uncertain",
            "risk": "low",
        }
    ]
