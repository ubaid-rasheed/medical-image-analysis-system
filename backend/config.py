"""Application configuration loaded from environment / .env."""
import os
from pathlib import Path

from dotenv import load_dotenv

# Project root: medical_image_system/
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-me")
DEBUG = os.getenv("FLASK_DEBUG", "1") == "1"
HOST = os.getenv("FLASK_HOST", "127.0.0.1")
PORT = int(os.getenv("FLASK_PORT", "5000"))

DB_ENGINE = os.getenv("DB_ENGINE", "sqlite").lower()
SQLITE_PATH = BASE_DIR / os.getenv("SQLITE_PATH", "database/medical_images.db")

MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "medical_image_system")

UPLOAD_FOLDER = BASE_DIR / "storage" / "uploads"
HEATMAP_FOLDER = BASE_DIR / "storage" / "heatmaps"
REPORT_FOLDER = BASE_DIR / "storage" / "reports"
FRONTEND_FOLDER = BASE_DIR / "frontend"
NLP_DATA_PATH = BASE_DIR / "nlp" / "data" / "medical_conditions.json"

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/jpg"}
ALLOWED_MODALITIES = {"X-Ray", "CT", "MRI", "Ultrasound"}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
