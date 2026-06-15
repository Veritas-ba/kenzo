"""
routes/community_routes.py — List & Join/Leave Communities
"""
from flask import Blueprint, request, jsonify
from backend.database import get_db
from backend.auth import login_required

community_bp = Blueprint("community", __name__, url_prefix="/api/communities")

def ok(data, code=200):
    data["success"] = True
    return jsonify(data), code

def err(msg, code=400):
    return jsonify({"success": False, "message": msg}), code


# ── LIST SEMUA COMMUNITIES ────────────────────────────────
@community_bp.route("", methods=["GET"])
@login_required
def list_communities():
    db   = get_db()
    rows = db.execute("SELECT * FROM communities ORDER BY member_count DESC").fetchall()

    # Cek mana yang sudah diikuti user
    joined_ids = {
        r["community_id"] for r in db.execute(
            "SELECT community_id FROM user_communities WHERE user_id=?",
            (request.user_id,)
        ).fetchall()
    }

    communities = [{
        "id"          : r["id"],
        "name"        : r["name"],
        "description" : r["description"],
        "member_count": r["member_count"],
        "color"       : r["color"],
        "joined"      : r["id"] in joined_ids,
    } for r in rows]

    return ok({"communities": communities})


# ── JOIN COMMUNITY ────────────────────────────────────────
@community_bp.route("/<int:community_id>/join", methods=["POST"])
@login_required
def join_community(community_id):
    db = get_db()
    exists = db.execute(
        "SELECT id FROM communities WHERE id=?", (community_id,)
    ).fetchone()
    if not exists:
        return err("Community tidak ditemukan.", 404)

    try:
        db.execute(
            "INSERT INTO user_communities (user_id, community_id) VALUES (?,?)",
            (request.user_id, community_id)
        )
        db.execute(
            "UPDATE communities SET member_count = member_count + 1 WHERE id=?",
            (community_id,)
        )
        db.commit()
    except Exception:
        return err("Kamu sudah bergabung di community ini.")

    return ok({"message": "Berhasil bergabung ke community."})


# ── LEAVE COMMUNITY ───────────────────────────────────────
@community_bp.route("/<int:community_id>/leave", methods=["DELETE"])
@login_required
def leave_community(community_id):
    db = get_db()
    row = db.execute(
        "SELECT * FROM user_communities WHERE user_id=? AND community_id=?",
        (request.user_id, community_id)
    ).fetchone()
    if not row:
        return err("Kamu belum bergabung di community ini.")

    db.execute(
        "DELETE FROM user_communities WHERE user_id=? AND community_id=?",
        (request.user_id, community_id)
    )
    db.execute(
        "UPDATE communities SET member_count = MAX(0, member_count - 1) WHERE id=?",
        (community_id,)
    )
    db.commit()
    return ok({"message": "Berhasil keluar dari community."})