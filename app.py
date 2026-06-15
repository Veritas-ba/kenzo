import os
from flask import Flask, send_from_directory, jsonify, request
from database import init_db
from routes.auth_routes import auth_bp
from routes.profile_routes import profile_bp
from routes.project_routes import project_bp
from routes.community_routes import community_bp

# ── App Setup ─────────────────────────────────────────────
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_DIR
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # 2 MB max upload


# ── CORS (manual) ─────────────────────────────────────────
@app.after_request
def add_cors(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    return response


# Register blueprints so API routes take precedence
app.register_blueprint(auth_bp)
app.register_blueprint(profile_bp)
app.register_blueprint(project_bp)
app.register_blueprint(community_bp)


@app.route("/", defaults={"path": ""}, methods=["GET", "OPTIONS"])
@app.route("/<path:path>", methods=["GET", "OPTIONS"])
def handle_root(path=""):
    if request.method == "OPTIONS":
        return jsonify({}), 200
    if path.startswith("api/") or path.startswith("uploads/"):
        return jsonify({"success": False, "message": "Not found."}), 404
    candidate = os.path.join(BASE_DIR, path)
    if path and os.path.isfile(candidate):
        return send_from_directory(BASE_DIR, path)
    return send_from_directory(BASE_DIR, "index.html")


# ── Static: Upload Files ───────────────────────────────────
@app.route("/uploads/<filename>")
def serve_upload(filename):
    return send_from_directory(UPLOAD_DIR, filename)


# ── Health Check ──────────────────────────────────────────
@app.route("/api/health")
def health():
    return jsonify({"success": True, "status": "running", "version": "1.0"})


# ── Error Handlers ────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return jsonify({"success": False, "message": "Endpoint tidak ditemukan."}), 404

@app.errorhandler(413)
def too_large(e):
    return jsonify({"success": False, "message": "File terlalu besar. Maksimal 2 MB."}), 413

@app.errorhandler(500)
def server_error(e):
    return jsonify({"success": False, "message": "Internal server error."}), 500


# ── Main ──────────────────────────────────────────────────
if __name__ == "__main__":
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    init_db()
    print("=" * 55)
    print("  Chaerulea Backend Server")
    print("  http://localhost:5000")
    print("  Tekan Ctrl+C untuk berhenti")
    print("=" * 55)
    app.run(debug=True, port=5000, host="0.0.0.0")
