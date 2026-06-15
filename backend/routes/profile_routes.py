"""
routes/profile_routes.py — Fetch & Update Profile, Upload Avatar
"""
import os, uuid
from flask import Blueprint, request, jsonify, current_app
from PIL import Image
from backend.database import get_db
from backend.auth import login_required

profile_bp = Blueprint("profile", __name__, url_prefix="/api/profile")

ALLOWED_EXT    = {"png", "jpg", "jpeg", "webp", "gif"}
MAX_SIZE_BYTES = 2 * 1024 * 1024   # 2 MB
THUMB_SIZE     = (256, 256)

def err(msg, code=400):
    return jsonify({"success": False, "message": msg}), code

def ok(data, code=200):
    data["success"] = True
    return jsonify(data), code

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT


# ── GET PROFILE ───────────────────────────────────────────
@profile_bp.route("", methods=["GET"])
@login_required
def get_profile():
    db  = get_db()
    row = db.execute("""
        SELECT u.username, u.email, u.created_at,
               p.display_name, p.bio, p.avatar_url,
               p.instagram_url, p.linkedin_url, p.github_url
        FROM users u
        LEFT JOIN profiles p ON p.user_id = u.id
        WHERE u.id = ?
    """, (request.user_id,)).fetchone()

    if not row:
        return err("User tidak ditemukan.", 404)

    # Hitung jumlah project & community
    project_count = db.execute(
        "SELECT COUNT(*) FROM projects WHERE user_id=?", (request.user_id,)
    ).fetchone()[0]
    community_count = db.execute(
        "SELECT COUNT(*) FROM user_communities WHERE user_id=?", (request.user_id,)
    ).fetchone()[0]

    return ok({
        "username"      : row["username"],
        "email"         : row["email"],
        "display_name"  : row["display_name"] or row["username"],
        "bio"           : row["bio"] or "",
        "avatar_url"    : row["avatar_url"] or "",
        "instagram_url" : row["instagram_url"] or "",
        "linkedin_url"  : row["linkedin_url"] or "",
        "github_url"    : row["github_url"] or "",
        "project_count" : project_count,
        "community_count": community_count,
        "member_since"  : row["created_at"],
    })


# ── UPDATE PROFILE ────────────────────────────────────────
@profile_bp.route("", methods=["PUT"])
@login_required
def update_profile():
    body = request.get_json(silent=True) or {}

    display_name   = (body.get("display_name")   or "").strip()
    bio            = (body.get("bio")            or "").strip()
    instagram_url  = (body.get("instagram_url")  or "").strip()
    linkedin_url   = (body.get("linkedin_url")   or "").strip()
    github_url     = (body.get("github_url")     or "").strip()

    if len(bio) > 300:
        return err("Bio maksimal 300 karakter.")

    db = get_db()
    db.execute("""
        UPDATE profiles
        SET display_name  = ?,
            bio           = ?,
            instagram_url = ?,
            linkedin_url  = ?,
            github_url    = ?,
            updated_at    = datetime('now')
        WHERE user_id = ?
    """, (display_name, bio, instagram_url, linkedin_url, github_url, request.user_id))
    db.commit()

    return ok({"message": "Profil berhasil diperbarui."})


# ── UPLOAD AVATAR ─────────────────────────────────────────
@profile_bp.route("/avatar", methods=["POST"])
@login_required
def upload_avatar():
    if "avatar" not in request.files:
        return err("File 'avatar' tidak ditemukan dalam request.")

    file = request.files["avatar"]
    if file.filename == "":
        return err("Nama file kosong.")
    if not allowed_file(file.filename):
        return err(f"Format file tidak didukung. Gunakan: {', '.join(ALLOWED_EXT)}.")

    # Cek ukuran file
    file.seek(0, 2)
    size = file.tell()
    file.seek(0)
    if size > MAX_SIZE_BYTES:
        return err("Ukuran file maksimal 2 MB.")

    # Simpan & resize
    ext       = file.filename.rsplit(".", 1)[1].lower()
    filename  = f"{request.user_id}_{uuid.uuid4().hex[:8]}.{ext}"
    upload_dir = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_dir, exist_ok=True)
    filepath  = os.path.join(upload_dir, filename)

    try:
        img = Image.open(file)
        img = img.convert("RGB")
        img.thumbnail(THUMB_SIZE, Image.LANCZOS)
        img.save(filepath, optimize=True, quality=85)
    except Exception:
        return err("File gambar tidak valid atau rusak.")

    # Hapus avatar lama jika ada
    db = get_db()
    old = db.execute("SELECT avatar_url FROM profiles WHERE user_id=?", (request.user_id,)).fetchone()
    if old and old["avatar_url"]:
        old_name = old["avatar_url"].split("/uploads/")[-1]
        old_path = os.path.join(upload_dir, old_name)
        if os.path.exists(old_path):
            os.remove(old_path)

    avatar_url = f"/uploads/{filename}"
    db.execute(
        "UPDATE profiles SET avatar_url=?, updated_at=datetime('now') WHERE user_id=?",
        (avatar_url, request.user_id)
    )
    db.commit()

    return ok({"message": "Foto profil berhasil diunggah.", "avatar_url": avatar_url})