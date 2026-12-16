"""Load medical images with Pillow (original file left unchanged on disk)."""
from pathlib import Path

from PIL import Image


def load_image(image_path: str) -> Image.Image:
    path = Path(image_path)
    with Image.open(path) as img:
        # Load into memory so the file handle can close; do not modify original file.
        return img.convert("RGB").copy()
