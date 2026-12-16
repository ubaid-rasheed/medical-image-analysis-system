"""Real preprocessing: resize + normalize (demo-ready, no model weights required)."""
import hashlib
import statistics

from PIL import Image


TARGET_SIZE = (224, 224)


def preprocess_image(image: Image.Image):
    """
    Resize to 224x224 and normalize pixels to [0, 1].
    Returns list-of-lists grayscale floats for heuristic stats (original file untouched).
    """
    resized = image.resize(TARGET_SIZE, Image.Resampling.BILINEAR).convert("L")
    pixels = list(resized.getdata())
    normalized = [p / 255.0 for p in pixels]
    return normalized


def image_content_hash(image_path: str) -> str:
    """Stable hash of file bytes for deterministic demo predictions."""
    h = hashlib.sha256()
    with open(image_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def array_stats(normalized_pixels) -> dict:
    """Intensity statistics used by the demo classifier heuristics."""
    mean = statistics.fmean(normalized_pixels)
    std = statistics.pstdev(normalized_pixels)
    sorted_px = sorted(normalized_pixels)
    n = len(sorted_px)
    p25 = sorted_px[n // 4]
    p75 = sorted_px[(3 * n) // 4]
    return {"mean": mean, "std": std, "p25": p25, "p75": p75}
