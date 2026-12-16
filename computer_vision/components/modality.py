"""Modality normalization helpers."""

SUPPORTED_FOR_ANALYSIS = {"X-Ray", "XRAY", "CHEST X-RAY", "CHEST_XRAY"}


def normalize_modality(modality: str = None) -> str:
    if not modality:
        return "Unknown"
    cleaned = modality.strip()
    mapping = {
        "x-ray": "X-Ray",
        "xray": "X-Ray",
        "chest x-ray": "X-Ray",
        "ct": "CT",
        "mri": "MRI",
        "ultrasound": "Ultrasound",
        "us": "Ultrasound",
    }
    return mapping.get(cleaned.lower(), cleaned)


def is_chest_xray(modality: str) -> bool:
    normalized = normalize_modality(modality)
    return normalized == "X-Ray"
