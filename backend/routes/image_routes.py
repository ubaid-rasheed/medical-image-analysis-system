"""Image upload, list, preview, analyze, and results APIs."""
import json
import uuid
from pathlib import Path

from flask import Blueprint, jsonify, request, send_file, session
from PIL import Image
from werkzeug.utils import secure_filename

from auth import login_required
from config import ALLOWED_EXTENSIONS, ALLOWED_MODALITIES, UPLOAD_FOLDER
from database import execute, fetchall_dicts, fetchone_dict, get_db
from services.cv_service import analyze_medical_image
from services.nlp_service import explain_analysis

image_bp = Blueprint("images", __name__, url_prefix="/api/images")


def _allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def _get_owned_image(conn, image_id, user_id):
    cur = execute(
        conn,
        "SELECT * FROM medical_images WHERE id = ? AND user_id = ?",
        (image_id, user_id),
    )
    return fetchone_dict(cur)


def _image_to_dict(row):
    return {
        "id": row["id"],
        "original_filename": row["original_filename"],
        "modality": row["modality"],
        "mime_type": row["mime_type"],
        "file_size": row["file_size"],
        "uploaded_at": str(row["uploaded_at"]) if row.get("uploaded_at") else None,
        "preview_url": f"/api/images/{row['id']}/file",
    }


@image_bp.route("/upload", methods=["POST"])
@login_required
def upload_image():
    user_id = session["user_id"]

    if "file" not in request.files:
        return jsonify({"error": "No file provided. Use form field 'file'."}), 400

    file = request.files["file"]
    modality = (request.form.get("modality") or "").strip()

    if not file or not file.filename:
        return jsonify({"error": "No file selected."}), 400
    if not _allowed_file(file.filename):
        return jsonify(
            {"error": "Unsupported file type. Please upload JPG, JPEG, or PNG."}
        ), 400
    if modality not in ALLOWED_MODALITIES:
        return jsonify(
            {
                "error": f"Invalid modality. Choose one of: {', '.join(sorted(ALLOWED_MODALITIES))}."
            }
        ), 400

    original_name = secure_filename(file.filename)
    ext = original_name.rsplit(".", 1)[1].lower()
    stored_name = f"{user_id}_{uuid.uuid4().hex}.{ext}"
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    dest = UPLOAD_FOLDER / stored_name

    # Save original bytes unchanged
    file.save(str(dest))

    # Validate it is a readable image (reject corrupt files)
    try:
        with Image.open(dest) as img:
            img.verify()
        mime = "image/png" if ext == "png" else "image/jpeg"
    except Exception:
        dest.unlink(missing_ok=True)
        return jsonify({"error": "Uploaded file is not a valid image."}), 400

    file_size = dest.stat().st_size

    with get_db() as conn:
        cur = execute(
            conn,
            """
            INSERT INTO medical_images
            (user_id, original_filename, stored_filename, file_path, modality, mime_type, file_size)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                original_name,
                stored_name,
                str(dest),
                modality,
                mime,
                file_size,
            ),
        )
        image_id = cur.lastrowid
        row = _get_owned_image(conn, image_id, user_id)

    return jsonify({"message": "Upload successful.", "image": _image_to_dict(row)}), 201


@image_bp.route("", methods=["GET"])
@login_required
def list_images():
    user_id = session["user_id"]
    with get_db() as conn:
        cur = execute(
            conn,
            """
            SELECT * FROM medical_images
            WHERE user_id = ?
            ORDER BY uploaded_at DESC, id DESC
            """,
            (user_id,),
        )
        rows = fetchall_dicts(cur)
    return jsonify({"images": [_image_to_dict(r) for r in rows]})


@image_bp.route("/<int:image_id>", methods=["GET"])
@login_required
def get_image(image_id):
    user_id = session["user_id"]
    with get_db() as conn:
        row = _get_owned_image(conn, image_id, user_id)
        if not row:
            return jsonify({"error": "Image not found."}), 404
        cur = execute(
            conn, "SELECT id FROM analysis_results WHERE image_id = ?", (image_id,)
        )
        has_analysis = fetchone_dict(cur) is not None
    data = _image_to_dict(row)
    data["has_analysis"] = has_analysis
    return jsonify(data)


@image_bp.route("/<int:image_id>/file", methods=["GET"])
@login_required
def serve_image_file(image_id):
    """Authenticated preview of the original uploaded image."""
    user_id = session["user_id"]
    with get_db() as conn:
        row = _get_owned_image(conn, image_id, user_id)
    if not row:
        return jsonify({"error": "Image not found."}), 404

    path = Path(row["file_path"])
    if not path.exists():
        return jsonify({"error": "Image file missing on disk."}), 404

    return send_file(path, mimetype=row["mime_type"], download_name=row["original_filename"])


@image_bp.route("/<int:image_id>/analyze", methods=["POST"])
@login_required
def analyze_image(image_id):
    user_id = session["user_id"]

    with get_db() as conn:
        row = _get_owned_image(conn, image_id, user_id)
        if not row:
            return jsonify({"error": "Image not found."}), 404

        image_path = row["file_path"]
        modality = row["modality"]

    try:
        cv_result = analyze_medical_image(
            image_path=image_path, modality=modality, image_id=image_id
        )
        nlp_result = explain_analysis(cv_result)
    except FileNotFoundError:
        return jsonify({"error": "Image file not found on disk."}), 404
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        return jsonify({"error": f"Analysis failed: {exc}"}), 500

    symptoms = nlp_result.get("common_symptoms") or []
    sources = nlp_result.get("sources") or []

    with get_db() as conn:
        # Upsert analysis result for this image
        existing = execute(
            conn, "SELECT id FROM analysis_results WHERE image_id = ?", (image_id,)
        )
        if fetchone_dict(existing):
            execute(
                conn,
                """
                UPDATE analysis_results SET
                    analysis_available = ?,
                    image_type = ?,
                    classification = ?,
                    confidence = ?,
                    model_name = ?,
                    message = ?,
                    explanation = ?,
                    condition_information = ?,
                    common_symptoms = ?,
                    suggested_specialist = ?,
                    sources_json = ?,
                    disclaimer = ?,
                    raw_cv_json = ?,
                    raw_nlp_json = ?
                WHERE image_id = ?
                """,
                (
                    1 if cv_result.get("analysis_available") else 0,
                    cv_result.get("image_type"),
                    cv_result.get("classification"),
                    cv_result.get("confidence"),
                    cv_result.get("model_name"),
                    cv_result.get("message"),
                    nlp_result.get("explanation"),
                    nlp_result.get("condition_information"),
                    json.dumps(symptoms),
                    nlp_result.get("suggested_specialist"),
                    json.dumps(sources),
                    nlp_result.get("disclaimer"),
                    json.dumps(cv_result),
                    json.dumps(nlp_result),
                    image_id,
                ),
            )
        else:
            execute(
                conn,
                """
                INSERT INTO analysis_results (
                    image_id, analysis_available, image_type, classification, confidence,
                    model_name, message, explanation, condition_information, common_symptoms,
                    suggested_specialist, sources_json, disclaimer, raw_cv_json, raw_nlp_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    image_id,
                    1 if cv_result.get("analysis_available") else 0,
                    cv_result.get("image_type"),
                    cv_result.get("classification"),
                    cv_result.get("confidence"),
                    cv_result.get("model_name"),
                    cv_result.get("message"),
                    nlp_result.get("explanation"),
                    nlp_result.get("condition_information"),
                    json.dumps(symptoms),
                    nlp_result.get("suggested_specialist"),
                    json.dumps(sources),
                    nlp_result.get("disclaimer"),
                    json.dumps(cv_result),
                    json.dumps(nlp_result),
                ),
            )

    return jsonify(
        {
            "message": "Analysis complete.",
            "cv": cv_result,
            "nlp": nlp_result,
            "results_url": f"/api/images/{image_id}/results",
        }
    )


@image_bp.route("/<int:image_id>/results", methods=["GET"])
@login_required
def get_results(image_id):
    user_id = session["user_id"]

    with get_db() as conn:
        image = _get_owned_image(conn, image_id, user_id)
        if not image:
            return jsonify({"error": "Image not found."}), 404

        cur = execute(
            conn, "SELECT * FROM analysis_results WHERE image_id = ?", (image_id,)
        )
        analysis = fetchone_dict(cur)

    if not analysis:
        return jsonify({"error": "No analysis results yet. Run analyze first."}), 404

    symptoms = []
    sources = []
    try:
        symptoms = json.loads(analysis["common_symptoms"] or "[]")
    except (TypeError, json.JSONDecodeError):
        symptoms = []
    try:
        sources = json.loads(analysis["sources_json"] or "[]")
    except (TypeError, json.JSONDecodeError):
        sources = []

    available = bool(analysis["analysis_available"])

    cv = {
        "image_id": image_id,
        "image_type": analysis["image_type"],
        "analysis_available": available,
        "classification": analysis["classification"] if available else None,
        "confidence": analysis["confidence"] if available else None,
        "model_name": analysis["model_name"] if available else None,
        "visualization_url": None,
    }
    if not available:
        cv["message"] = analysis["message"] or (
            "AI analysis is not available for this image type."
        )

    nlp = {
        "explanation": analysis["explanation"],
        "condition_information": analysis["condition_information"],
        "common_symptoms": symptoms,
        "suggested_specialist": analysis["suggested_specialist"],
        "sources": sources,
        "disclaimer": analysis["disclaimer"]
        or "This system is not a substitute for professional medical evaluation.",
    }

    return jsonify(
        {
            "image": _image_to_dict(image),
            "cv": cv,
            "nlp": nlp,
        }
    )
