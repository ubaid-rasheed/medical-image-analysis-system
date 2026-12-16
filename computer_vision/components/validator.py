"""Validate image files before analysis."""
from pathlib import Path

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def validate_image_file(image_path: str) -> None:
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")
    if path.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type '{path.suffix}'. Allowed: JPG, JPEG, PNG."
        )
    if path.stat().st_size == 0:
        raise ValueError("Image file is empty.")
