"""Format CV pipeline output to the API contract."""


def format_supported(image_id, classification: str, confidence: float, model_name: str) -> dict:
    return {
        "image_id": image_id,
        "image_type": "X-Ray",
        "analysis_available": True,
        "classification": classification,
        "confidence": confidence,
        "model_name": model_name,
        "visualization_url": None,
    }


def format_unsupported(image_id, image_type: str) -> dict:
    return {
        "image_id": image_id,
        "image_type": image_type,
        "analysis_available": False,
        "classification": None,
        "confidence": None,
        "model_name": None,
        "message": "AI analysis is not available for this image type.",
    }
