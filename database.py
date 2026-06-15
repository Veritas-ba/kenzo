"""
database.py — Inisialisasi & koneksi SQLite (moved to project root)
"""
import sqlite3, os

DB_PATH = os.path.join(os.path.dirname(__file__), "database", "app.db")

def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row   # akses kolom pakai nama
    db.execute("PRAGMA foreign_keys = ON")
    return db

def init_db():
    """Buat semua tabel jika belum ada."""
    with get_db() as db:
        db.executescript("""
        -- ── USERS ──────────────────────────────────────────
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT    UNIQUE NOT NULL,
            email         TEXT    UNIQUE NOT NULL,
            password_hash TEXT    NOT NULL,
            created_at    TEXT    DEFAULT (datetime('now'))
        );

        -- ── PROFILES ───────────────────────────────────────
        CREATE TABLE IF NOT EXISTS profiles (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id       INTEGER UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            display_name  TEXT    DEFAULT '',
            bio           TEXT    DEFAULT '',
            avatar_url    TEXT    DEFAULT '',
            instagram_url TEXT    DEFAULT '',
            linkedin_url  TEXT    DEFAULT '',
            github_url    TEXT    DEFAULT '',
            updated_at    TEXT    DEFAULT (datetime('now'))
        );

        -- ── PROJECTS ───────────────────────────────────────
        CREATE TABLE IF NOT EXISTS projects (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            title       TEXT    NOT NULL,
            description TEXT    DEFAULT '',
            emoji       TEXT    DEFAULT '🎨',
            color       TEXT    DEFAULT 'c',
            created_at  TEXT    DEFAULT (datetime('now'))
        );

        -- ── COMMUNITIES ────────────────────────────────────
        CREATE TABLE IF NOT EXISTS communities (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL,
            description TEXT    DEFAULT '',
            member_count INTEGER DEFAULT 0,
            color       TEXT    DEFAULT 'teal',
            created_at  TEXT    DEFAULT (datetime('now'))
        );

        -- ── USER_COMMUNITIES (many-to-many) ────────────────
        CREATE TABLE IF NOT EXISTS user_communities (
            user_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            community_id INTEGER NOT NULL REFERENCES communities(id) ON DELETE CASCADE,
            joined_at    TEXT    DEFAULT (datetime('now')),
            PRIMARY KEY (user_id, community_id)
        );

        -- Seed communities jika kosong
        INSERT OR IGNORE INTO communities (id, name, member_count, color) VALUES
            (1, 'UI/UX Designers',   1200, 'teal'),
            (2, 'Motion Design',      840, 'coral'),
            (3, 'Branding & Identity',2100,'teal'),
            (4, 'Illustration',        630,'coral'),
            (5, 'Web Dev & Design',   3400,'teal');
        """)
    print(f"[DB] Database siap -> {DB_PATH}")

if __name__ == "__main__":
    init_db()
    print("Database berhasil diinisialisasi.")
