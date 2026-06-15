"""
routes/project_routes.py — CRUD Projects (moved to project root)
"""
from flask import Blueprint, request, jsonify
from database import get_db
from auth import login_required

project_bp = Blueprint("project", __name__, url_prefix="/api/projects")

def err(msg, code=400):
    return jsonify({"success": False, "message": msg}), code

def ok(data, code=200):
    data["success"] = True
    return jsonify(data), code

def row_to_dict(row):
    return {
        "id"         : row["id"],
        "title"      : row["title"],
        "description": row["description"],
        "emoji"      : row["emoji"],
        "color"      : row["color"],
        "created_at" : row["created_at"],
    }


# ── GET ALL PROJECTS ──────────────────────────────────────
@project_bp.route("", methods=["GET"])
@login_required
def get_projects():
    db   = get_db()
    rows = db.execute(
        "SELECT * FROM projects WHERE user_id=? ORDER BY created_at DESC",
        (request.user_id,)
    ).fetchall()
    return ok({"projects": [row_to_dict(r) for r in rows]})


# ── CREATE PROJECT ────────────────────────────────────────
@project_bp.route("", methods=["POST"])
@login_required
def create_project():
    body  = request.get_json(silent=True) or {}
    title = (body.get("title") or "").strip()
    if not title:
        return err("Judul project wajib diisi.")

    db  = get_db()
    cur = db.execute(
        "INSERT INTO projects (user_id, title, description, emoji, color) VALUES (?,?,?,?,?)",
        (request.user_id,
         title,
         (body.get("description") or "").strip(),
         body.get("emoji", "🎨"),
         body.get("color", "c"))
    )
    db.commit()
    row = db.execute("SELECT * FROM projects WHERE id=?", (cur.lastrowid,)).fetchone()
    return ok({"message": "Project berhasil dibuat.", "project": row_to_dict(row)}, 201)


# ── UPDATE PROJECT ────────────────────────────────────────
@project_bp.route("/<int:project_id>", methods=["PUT"])
@login_required
def update_project(project_id):
    db  = get_db()
    row = db.execute(
        "SELECT * FROM projects WHERE id=? AND user_id=?", (project_id, request.user_id)
    ).fetchone()
    if not row:
        return err("Project tidak ditemukan.", 404)

    body = request.get_json(silent=True) or {}
    db.execute("""
        UPDATE projects SET title=?, description=?, emoji=?, color=?
        WHERE id=? AND user_id=?
    """, (
        (body.get("title") or row["title"]).strip(),
        (body.get("description") or row["description"]).strip(),
        body.get("emoji", row["emoji"]),
        body.get("color", row["color"]),
        project_id, request.user_id
    ))
    db.commit()
    return ok({"message": "Project berhasil diperbarui."})


# ── DELETE PROJECT ───────────────────────────────────────
@project_bp.route("/<int:project_id>", methods=["DELETE"])
@login_required
def delete_project(project_id):
    db = get_db()
    row = db.execute(
        "SELECT id FROM projects WHERE id=? AND user_id=?", (project_id, request.user_id)
    ).fetchone()
    if not row:
        return err("Project tidak ditemukan.", 404)

    db.execute("DELETE FROM projects WHERE id=?", (project_id,))
    db.commit()
    return ok({"message": "Project berhasil dihapus."})
