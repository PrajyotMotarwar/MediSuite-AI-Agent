from __future__ import annotations

from medisuite.agents.base import HealthcareAgent


class DietAgent(HealthcareAgent):
    name = "diet"

    def run(self, payload: dict) -> dict:
        conditions = {item.lower() for item in payload.get("conditions", [])}
        preference = payload.get("preference", "vegetarian")
        foods = ["Vegetables", "Whole grains", "Fruit", "Legumes", "Unsalted nuts"]
        avoid = ["Sugary drinks", "Highly processed foods", "Excess sodium"]
        if any("diabet" in item for item in conditions):
            foods.extend(["High-fiber carbohydrates", "Non-starchy vegetables"])
            avoid.extend(["Refined sweets", "Large portions of white rice or bread"])
        if any("hypertension" in item or "blood pressure" in item for item in conditions):
            foods.extend(["Potassium-rich foods when medically appropriate"])
            avoid.extend(["Processed meats", "Salty packaged snacks"])
        if any("kidney" in item for item in conditions):
            avoid.append("Unsupervised high-potassium or high-protein diets")
        if preference == "non-vegetarian":
            foods.extend(["Fish", "Skinless poultry", "Eggs"])
        elif preference == "vegan":
            foods.extend(["Tofu", "Tempeh", "Fortified plant milk"])
        plan = {
            "preference": preference,
            "foods_to_eat": list(dict.fromkeys(foods)),
            "foods_to_avoid": list(dict.fromkeys(avoid)),
            "sample_day": {
                "breakfast": "Oats with fruit and an appropriate protein source",
                "lunch": "Vegetable-rich whole-grain bowl with lean protein",
                "dinner": "Half vegetables, one-quarter protein, one-quarter whole grain",
                "snacks": "Fruit, yogurt, or unsalted nuts as appropriate",
            },
            "notes": [
                "Account for allergies and clinician-prescribed restrictions.",
                "A registered dietitian should personalize plans for complex conditions.",
            ],
            "ai_enhanced": False,
        }
        return self.enrich(
            prompt="Create a safe, practical one-day diet plan. Do not contradict allergies or medical restrictions.",
            payload=payload,
            fallback=plan,
        )
