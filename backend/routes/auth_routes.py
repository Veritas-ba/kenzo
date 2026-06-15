"""
routes/auth_routes.py — Sign Up & Sign In
"""
import re
from flask import Blueprint, request, jsonify
from backend.database import get_db
from backend.auth import hash_password, check_password, make_token

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

def err(msg, code=400):
    return jsonify({"success": False, "message": msg}), code

def ok(data, code=200):
    data["success"] = True
    return jsonify(data), code

def valid_email(email):
    return bool(re.match(r"^[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}$", email))


# ── SIGN UP ───────────────────────────────────────────────
@auth_bp.route("/signup", methods=["POST"])
def signup():
    body     = request.get_json(silent=True) or {}
    username = (body.get("username") or "").strip()
    email    = (body.get("email")    or "").strip().lower()
    password = (body.get("password") or "").strip()
    confirm  = (body.get("confirm")  or "").strip()

    # Validasi input
    if not username or len(username) < 3:
        return err("Username minimal 3 karakter.")
    if not valid_email(email):
        return err("Format email tidak valid.")
    if len(password) < 6:
        return err("Password minimal 6 karakter.")
    if password != confirm:
        return err("Konfirmasi password tidak cocok.")

    db = get_db()
    try:
        # Simpan user
        cur = db.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?,?,?)",
            (username, email, hash_password(password))
        )
        user_id = cur.lastrowid

        # Buat profil kosong otomatis
        db.execute(
            "INSERT INTO profiles (user_id, display_name) VALUES (?,?)",
            (user_id, username)
        )
        db.commit()
    except Exception as e:
        db.rollback()
        msg = str(e)
        if "username" in msg:
            return err("Username sudah digunakan.")
        if "email" in msg:
            return err("Email sudah terdaftar.")
        return err("Terjadi kesalahan server.", 500)

    token = make_token(user_id, username)
    return ok({"message": "Registrasi berhasil!", "token": token, "username": username}, 201)


# ── SIGN IN ───────────────────────────────────────────────
@auth_bp.route("/signin", methods=["POST"])
def signin():
    body     = request.get_json(silent=True) or {}
    username = (body.get("username") or "").strip()
    password = (body.get("password") or "").strip()

    if not username or not password:
        return err("Username dan password wajib diisi.")

    db   = get_db()
    user = db.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()

    if not user or not check_password(password, user["password_hash"]):
        return err("Username atau password salah.")

    token = make_token(user["id"], user["username"])
    return ok({"message": "Login berhasil!", "token": token, "username": user["username"]})