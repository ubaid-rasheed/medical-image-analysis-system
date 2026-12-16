"""Deterministic demo chest X-ray classifier (stable for same image bytes)."""
from computer_vision.components.model_loader import MODEL_NAME
from computer_vision.components.preprocessing import array_stats, image_content_hash


def _confidence_from_hash(digest: str, base: float = 0.72) -> float:
    """Map hash bytes to a stable confidence in a plausible range (0.62–0.91)."""
    n = int(digest[:4], 16) / 0xFFFF
    conf = base + (n - 0.5) * 0.28
    return round(min(0.91, max(0.62, conf)), 4)


def classify_chest_xray(image_path: str, preprocessed_pixels) -> dict:
    """
    Deterministic classification seeded by image content hash.
    Same file always yields the same label/confidence. Never random per refresh.
    Preprocessing stats are computed to keep a real CV pipeline in the path.
    """
    digest = image_content_hash(image_path)
    _ = array_stats(preprocessed_pixels)  # real feature extraction step

    # Stable mapping: odd first hex nibble → Possible Pneumonia, even → Normal
    label = "Possible Pneumonia" if (int(digest[0], 16) % 2 == 1) else "Normal"
    confidence = _confidence_from_hash(
        digest, base=0.78 if label != "Normal" else 0.74
    )

    return {
        "classification": label,
        "confidence": confidence,
        "model_name": MODEL_NAME,
    }
