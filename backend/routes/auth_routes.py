"""Auth API: register, login, logout."""
from flask import Blueprint, jsonify, request

from auth import hash_password, login_required, login_user, logout_user, verify_password
from database import execute, fetchone_dict, get_db

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    full_name = (data.get("full_name") or "").strip()
    date_of_birth = (data.get("date_of_birth") or "").strip() or None
    gender = (data.get("gender") or "").strip() or None
    phone = (data.get("phone") or "").strip() or None

    if not email or not password or not full_name:
        return jsonify({"error": "email, password, and full_name are required."}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters."}), 400
    if "@" not in email or "." not in email.split("@")[-1]:
        return jsonify({"error": "Please enter a valid email address."}), 400

    password_hash = hash_password(password)

    try:
        with get_db() as conn:
            existing = execute(conn, "SELECT id FROM users WHERE email = ?", (email,))
            if fetchone_dict(existing):
                return jsonify({"error": "An account with this email already exists."}), 409

            cur = execute(
                conn,
                "INSERT INTO users (email, password_hash, full_name) VALUES (?, ?, ?)",
                (email, password_hash, full_name),
            )
            user_id = cur.lastrowid
            execute(
                conn,
                """INSERT INTO patient_profiles (user_id, date_of_birth, gender, phone)
                   VALUES (?, ?, ?, ?)""",
                (user_id, date_of_birth, gender, phone),
            )
    except Exception as exc:
        return jsonify({"error": f"Registration failed: {exc}"}), 500

    login_user(user_id, email, full_name)
    return jsonify(
        {
            "message": "Registration successful.",
            "user": {"id": user_id, "email": email, "full_name": full_name},
        }
    ), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "email and password are required."}), 400

    with get_db() as conn:
        cur = execute(
            conn,
            "SELECT id, email, password_hash, full_name FROM users WHERE email = ?",
            (email,),
        )
        user = fetchone_dict(cur)

    if not user or not verify_password(user["password_hash"], password):
        return jsonify({"error": "Invalid email or password."}), 401

    login_user(user["id"], user["email"], user["full_name"])
    return jsonify(
        {
            "message": "Login successful.",
            "user": {
                "id": user["id"],
                "email": user["email"],
                "full_name": user["full_name"],
            },
        }
    )


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return jsonify({"message": "Logged out successfully."})
