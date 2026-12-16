"""Patient profile API."""
from flask import Blueprint, jsonify, session

from auth import login_required
from database import execute, fetchone_dict, get_db

patient_bp = Blueprint("patient", __name__, url_prefix="/api/patient")


@patient_bp.route("/profile", methods=["GET"])
@login_required
def profile():
    user_id = session["user_id"]
    with get_db() as conn:
        cur = execute(
            conn,
            """
            SELECT u.id, u.email, u.full_name, u.created_at,
                   p.date_of_birth, p.gender, p.phone, p.notes
            FROM users u
            LEFT JOIN patient_profiles p ON p.user_id = u.id
            WHERE u.id = ?
            """,
            (user_id,),
        )
        row = fetchone_dict(cur)

    if not row:
        return jsonify({"error": "Profile not found."}), 404

    return jsonify(
        {
            "id": row["id"],
            "email": row["email"],
            "full_name": row["full_name"],
            "created_at": str(row["created_at"]) if row.get("created_at") else None,
            "date_of_birth": row.get("date_of_birth"),
            "gender": row.get("gender"),
            "phone": row.get("phone"),
            "notes": row.get("notes"),
        }
    )
