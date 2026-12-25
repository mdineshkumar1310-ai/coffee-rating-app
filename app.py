"""Coffee Rating Application - Flask + SQLite."""
import os
import sqlite3

from flask import Flask, jsonify, render_template

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB = os.path.join(BASE_DIR, "database", "coffee.db")

COFFEES = ["Espresso", "Cappuccino", "Latte", "Americano", "Mocha", "Flat White"]


def get_db(app):
    # A new connection per request; timeout makes concurrent writers wait safely.
    conn = sqlite3.connect(app.config["DATABASE"], timeout=30)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(app):
    os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)
    conn = get_db(app)
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS items ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "name TEXT NOT NULL UNIQUE, "
            "votes INTEGER NOT NULL DEFAULT 0)"
        )
        # Seed only when empty; INSERT OR IGNORE also guards against duplicates.
        count = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT OR IGNORE INTO items (name, votes) VALUES (?, 0)",
                [(name,) for name in COFFEES],
            )
        conn.commit()
    finally:
        conn.close()


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DATABASE"] = db_path or DEFAULT_DB
    init_db(app)

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/items", methods=["GET"])
    def get_items():
        conn = get_db(app)
        try:
            rows = conn.execute(
                "SELECT id, name, votes FROM items ORDER BY votes DESC, id ASC"
            ).fetchall()
        finally:
            conn.close()
        return jsonify([dict(r) for r in rows])

    @app.route("/items/<int:item_id>/vote", methods=["POST"])
    def vote(item_id):
        conn = get_db(app)
        try:
            cur = conn.execute(
                "UPDATE items SET votes = votes + 1 WHERE id = ?", (item_id,)
            )
            if cur.rowcount == 0:
                conn.rollback()
                return jsonify({"error": f"Coffee with id {item_id} not found"}), 404
            conn.commit()
            row = conn.execute(
                "SELECT id, name, votes FROM items WHERE id = ?", (item_id,)
            ).fetchone()
        finally:
            conn.close()
        return jsonify(dict(row))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
