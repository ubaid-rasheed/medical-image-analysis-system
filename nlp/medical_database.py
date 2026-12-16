"""Load curated medical condition content from JSON (no invented prescriptions)."""
import json
from pathlib import Path

DEFAULT_DISCLAIMER = (
    "This system is not a substitute for professional medical evaluation."
)


class MedicalDatabase:
    def __init__(self, json_path: Path):
        self.json_path = Path(json_path)
        self._data = {}
        self.reload()

    def reload(self):
        with open(self.json_path, "r", encoding="utf-8") as f:
            self._data = json.load(f)

    def get_condition(self, key: str) -> dict:
        if key in self._data:
            return self._data[key]
        return self._data.get("Unavailable", {})

    def disclaimer(self) -> str:
        return DEFAULT_DISCLAIMER
