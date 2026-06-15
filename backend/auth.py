"""
auth.py — Utilitas autentikasi (hash password, JWT)
"""
import hashlib, os
import jwt
from functools import wraps
from flask import request, jsonify

SECRET_KEY = os.environ.get("JWT_SECRET", "chaerulea-secret-2025-xK9p")
ALGORITHM  = "HS256"

# ── Password ──────────────────────────────────────────────
def hash_password(password: str) -> str:
    salted = password + SECRET_KEY
    return hashlib.sha256(salted.encode()).hexdigest()

def check_password(plain: str, hashed: str) -> bool:
    return hash_password(plain) == hashed

# ── JWT (tanpa expire) ────────────────────────────────────
def make_token(user_id: int, username: str) -> str:
    payload = {
        "sub"      : user_id,
        "username" : username,
        # Tidak ada "exp" — token berlaku selamanya
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str):
    try:
        # options={"verify_exp": False} memastikan tidak error
        # meski payload tidak punya field exp sama sekali
        return jwt.decode(
            token, SECRET_KEY,
            algorithms=[ALGORITHM],
            options={"verify_exp": False}
        )
    except jwt.InvalidTokenError:
        return None

# ── Middleware dekorator ──────────────────────────────────
def login_required(f):
    """Dekorator: route hanya bisa diakses dengan JWT valid."""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"success": False, "message": "Token tidak ditemukan."}), 401
        token = auth_header.split(" ", 1)[1]
        payload = decode_token(token)
        if payload is None:
            return jsonify({"success": False, "message": "Token tidak valid."}), 401
        request.user_id  = payload["sub"]
        request.username = payload["username"]
        return f(*args, **kwargs)
    return decorated