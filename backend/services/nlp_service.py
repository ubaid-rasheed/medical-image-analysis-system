"""Adapter: Flask backend → nlp package."""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config import NLP_DATA_PATH
from nlp.explanation import explain_from_path


def explain_analysis(cv_result: dict) -> dict:
    """Build NLP explanation from CV result using curated medical content."""
    return explain_from_path(cv_result, NLP_DATA_PATH)
