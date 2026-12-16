"""Model loader — DenseNet121 placeholder; MVP uses deterministic demo classifier."""

MODEL_NAME = "DemoChestXRayClassifier"
PRODUCTION_MODEL_NOTE = (
    "Production deployments would use DenseNet121 / a fine-tuned chest X-ray model. "
    "This MVP uses DemoChestXRayClassifier for a stable, runnable demo without large weights."
)


def load_model():
    """
    Attempt to load a torch DenseNet121 model if available with weights.
    Returns (model_or_None, model_name, note).
    """
    # Torch + pretrained weights are optional and often too heavy for a quick demo.
    # We intentionally fall back to the deterministic demo classifier.
    return None, MODEL_NAME, PRODUCTION_MODEL_NOTE
