"""
Computer vision entry point.
Called by backend/services/cv_service.py — frontend never talks to this directly.
"""
from computer_vision.components.classifier import classify_chest_xray
from computer_vision.components.loader import load_image
from computer_vision.components.modality import is_chest_xray, normalize_modality
from computer_vision.components.preprocessing import preprocess_image
from computer_vision.components.result_formatter import format_supported, format_unsupported
from computer_vision.components.validator import validate_image_file


def analyze_medical_image(image_path: str, modality: str = None, image_id=None) -> dict:
    """
    Analyze a medical image.
    - Chest X-ray: preprocess + deterministic demo classifier
    - CT / MRI / Ultrasound: analysis_available=false (never fake predictions)
    """
    validate_image_file(image_path)
    image_type = normalize_modality(modality)

    if not is_chest_xray(image_type):
        unsupported = image_type if image_type in {"CT", "MRI", "Ultrasound"} else (
            normalize_modality(modality) if modality else "Unsupported"
        )
        if unsupported == "X-Ray":
            unsupported = "Unsupported"
        return format_unsupported(image_id, unsupported)

    image = load_image(image_path)
    pixels = preprocess_image(image)
    result = classify_chest_xray(image_path, pixels)
    return format_supported(
        image_id=image_id,
        classification=result["classification"],
        confidence=result["confidence"],
        model_name=result["model_name"],
    )
