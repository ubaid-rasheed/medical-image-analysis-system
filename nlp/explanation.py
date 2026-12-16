"""NLP explanation builder from CV results + curated medical content."""
from pathlib import Path

from nlp.medical_database import DEFAULT_DISCLAIMER, MedicalDatabase


def build_explanation(cv_result: dict, medical_db: MedicalDatabase) -> dict:
    """
    Return NLP payload matching the required contract.
    Uses ONLY curated content from medical_conditions.json.
    """
    if not cv_result.get("analysis_available"):
        condition = medical_db.get_condition("Unavailable")
        explanation = condition.get(
            "explanation",
            cv_result.get(
                "message",
                "AI analysis is not available for this image type.",
            ),
        )
        return {
            "explanation": explanation,
            "condition_information": condition.get("condition_information", ""),
            "common_symptoms": condition.get("common_symptoms", []),
            "suggested_specialist": condition.get("suggested_specialist", ""),
            "sources": condition.get("sources", []),
            "disclaimer": DEFAULT_DISCLAIMER,
        }

    label = cv_result.get("classification") or "Normal"
    condition = medical_db.get_condition(label)
    confidence = cv_result.get("confidence")
    model_name = cv_result.get("model_name") or "unknown model"

    base_explanation = condition.get("explanation", "")
    conf_note = ""
    if confidence is not None:
        conf_pct = round(float(confidence) * 100, 1)
        conf_note = (
            f" The demo model ({model_name}) returned a confidence score of "
            f"{conf_pct}% for the label “{label}”. "
            "Confidence is a model score, not a disease probability."
        )

    return {
        "explanation": base_explanation + conf_note,
        "condition_information": condition.get("condition_information", ""),
        "common_symptoms": condition.get("common_symptoms", []),
        "suggested_specialist": condition.get("suggested_specialist", ""),
        "sources": condition.get("sources", []),
        "disclaimer": DEFAULT_DISCLAIMER,
    }


def explain_from_path(cv_result: dict, json_path: Path) -> dict:
    db = MedicalDatabase(json_path)
    return build_explanation(cv_result, db)
