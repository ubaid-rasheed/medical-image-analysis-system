"""Adapter: Flask backend → computer_vision package."""
import sys
from pathlib import Path

# Ensure project root is on sys.path so computer_vision imports resolve
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from computer_vision.app import analyze_medical_image as _analyze


def analyze_medical_image(image_path, modality=None, image_id=None):
    """Proxy to CV pipeline. Frontend must not call CV directly."""
    return _analyze(image_path=image_path, modality=modality, image_id=image_id)
