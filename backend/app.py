"""
Medical Image Analysis System — Flask application entry point.
Run from project root or backend/:  python backend/app.py
"""
import sys
from datetime import timedelta
from pathlib import Path

# Ensure backend/ is on path for local imports (config, database, auth, routes)
BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_DIR.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from flask import Flask, jsonify, redirect, send_from_directory, session
from flask_cors import CORS

from config import (
    DEBUG,
    FRONTEND_FOLDER,
    HOST,
    MAX_CONTENT_LENGTH,
    PORT,
    SECRET_KEY,
    SESSION_COOKIE_HTTPONLY,
    SESSION_COOKIE_SAMESITE,
    UPLOAD_FOLDER,
)
from database import get_active_engine, init_db
from routes.auth_routes import auth_bp
from routes.image_routes import image_bp
from routes.patient_routes import patient_bp


def create_app():
    app = Flask(
        __name__,
        static_folder=str(FRONTEND_FOLDER),
        static_url_path="",
    )
    app.secret_key = SECRET_KEY
    app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH
    app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(hours=12)
    app.config["SESSION_COOKIE_HTTPONLY"] = SESSION_COOKIE_HTTPONLY
    app.config["SESSION_COOKIE_SAMESITE"] = SESSION_COOKIE_SAMESITE

    # Same-origin frontend + API; credentials needed for session cookies
    CORS(app, supports_credentials=True)

    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

    engine = init_db()
    app.config["DB_ENGINE_ACTIVE"] = engine

    app.register_blueprint(auth_bp)
    app.register_blueprint(patient_bp)
    app.register_blueprint(image_bp)

    @app.route("/")
    def index():
        return send_from_directory(FRONTEND_FOLDER, "index.html")

    @app.route("/<path:page>")
    def frontend_pages(page):
        # Serve HTML/CSS/JS pages; API paths handled by blueprints
        if page.startswith("api/"):
            return jsonify({"error": "Not found"}), 404
        target = FRONTEND_FOLDER / page
        if target.is_file():
            return send_from_directory(FRONTEND_FOLDER, page)
        # Allow /login → login.html convenience
        html_name = page if page.endswith(".html") else f"{page}.html"
        html_path = FRONTEND_FOLDER / html_name
        if html_path.is_file():
            return send_from_directory(FRONTEND_FOLDER, html_name)
        return jsonify({"error": "Page not found"}), 404

    @app.route("/api/health")
    def health():
        return jsonify(
            {
                "status": "ok",
                "db_engine": get_active_engine(),
                "authenticated": bool(session.get("user_id")),
            }
        )

    @app.errorhandler(413)
    def too_large(_err):
        return jsonify({"error": "File too large. Maximum upload size is 16 MB."}), 413

    return app


app = create_app()


if __name__ == "__main__":
    print("=" * 60)
    print("Medical Image Analysis System")
    print(f"DB engine : {get_active_engine()}")
    print(f"Open UI   : http://{HOST}:{PORT}/")
    print("=" * 60)
    app.run(host=HOST, port=PORT, debug=DEBUG)
