"""Password hashing and session helpers."""
from functools import wraps

from flask import jsonify, session
from werkzeug.security import check_password_hash, generate_password_hash


def hash_password(password: str) -> str:
    # pbkdf2 is portable on macOS system Python (scrypt may be unavailable)
    return generate_password_hash(password, method="pbkdf2:sha256")


def verify_password(password_hash: str, password: str) -> bool:
    return check_password_hash(password_hash, password)


def login_user(user_id: int, email: str, full_name: str):
    session.clear()
    session["user_id"] = user_id
    session["email"] = email
    session["full_name"] = full_name
    session.permanent = True


def logout_user():
    session.clear()


def current_user_id():
    return session.get("user_id")


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return jsonify({"error": "Authentication required. Please log in."}), 401
        return fn(*args, **kwargs)

    return wrapper
