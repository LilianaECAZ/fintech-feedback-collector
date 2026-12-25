import json
import logging
import os
import sqlite3
import time
from datetime import UTC, datetime
from pathlib import Path
from threading import Lock
from uuid import uuid4

from flask import Flask, jsonify, request

CATEGORIES = {"payments", "cards", "mobile_banking", "other"}
RATE_LIMIT = 30
RATE_WINDOW_SECONDS = 60
_rate_lock = Lock()
_rate_events = {}

class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
        })

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        DATABASE=os.getenv("DATABASE_PATH", "feedback.db"),
        API_KEY=os.getenv("API_KEY", "change-this-development-key"),
    )
    if test_config:
        app.config.update(test_config)

    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    app.logger.handlers = [handler]
    app.logger.setLevel(logging.INFO)

    def connect_db():
        db = sqlite3.connect(app.config["DATABASE"])
        db.row_factory = sqlite3.Row
        return db

    def init_db():
        Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
        with connect_db() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS feedback (
                    id TEXT PRIMARY KEY,
                    category TEXT NOT NULL,
                    rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
                    message TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    init_db()

    def error(message, status):
        return jsonify({"error": {"message": message, "status": status}}), status

    def is_rate_limited():
        key = request.remote_addr or "unknown"
        now = time.monotonic()
        with _rate_lock:
            events = [t for t in _rate_events.get(key, []) if now - t < RATE_WINDOW_SECONDS]
            if len(events) >= RATE_LIMIT:
                _rate_events[key] = events
                return True
            events.append(now)
            _rate_events[key] = events
        return False

    @app.before_request
    def apply_rate_limit():
        if request.path.startswith("/v1/") and is_rate_limited():
            return error("Rate limit exceeded. Try again later.", 429)

    def require_api_key():
        supplied = request.headers.get("X-API-Key", "")
        expected = app.config["API_KEY"]
        if not supplied or supplied != expected:
            return error("A valid API key is required.", 401)
        return None

    @app.get("/")
    def index():
        return jsonify({
            "service": "Fintech Feedback Collector API",
            "endpoints": {
                "health": "GET /v1/health",
                "submit_feedback": "POST /v1/feedback",
                "list_feedback": "GET /v1/feedback (X-API-Key required)",
                "get_feedback": "GET /v1/feedback/<id> (X-API-Key required)",
            },
        }), 200

    @app.get("/v1/health")
    def health():
        try:
            with connect_db() as db:
                db.execute("SELECT 1").fetchone()
            return jsonify({"status": "healthy"}), 200
        except sqlite3.Error:
            app.logger.exception("Health check failed")
            return error("Service temporarily unavailable.", 503)

    @app.post("/v1/feedback")
    def submit_feedback():
        if not request.is_json:
            return error("Content-Type must be application/json.", 415)
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return error("Request body must be a JSON object.", 400)

        category = data.get("category")
        rating = data.get("rating")
        message = data.get("message")

        if category not in CATEGORIES:
            return error("category must be payments, cards, mobile_banking, or other.", 400)
        if isinstance(rating, bool) or not isinstance(rating, int) or not 1 <= rating <= 5:
            return error("rating must be an integer from 1 to 5.", 400)
        if not isinstance(message, str) or not message.strip() or len(message.strip()) > 1000:
            return error("message must contain 1 to 1000 characters.", 400)

        item_id = str(uuid4())
        created_at = datetime.now(UTC).isoformat()
        try:
            with connect_db() as db:
                db.execute(
                    "INSERT INTO feedback (id, category, rating, message, created_at) VALUES (?, ?, ?, ?, ?)",
                    (item_id, category, rating, message.strip(), created_at),
                )
            app.logger.info("Feedback submitted")
            return jsonify({
                "id": item_id, "category": category, "rating": rating,
                "message": message.strip(), "created_at": created_at
            }), 201
        except sqlite3.Error:
            app.logger.exception("Could not save feedback")
            return error("Could not save feedback.", 500)

    @app.get("/v1/feedback")
    def list_feedback():
        auth_error = require_api_key()
        if auth_error:
            return auth_error
        try:
            with connect_db() as db:
                rows = db.execute(
                    "SELECT id, category, rating, message, created_at FROM feedback ORDER BY created_at DESC"
                ).fetchall()
            return jsonify({"items": [dict(row) for row in rows], "count": len(rows)}), 200
        except sqlite3.Error:
            app.logger.exception("Could not retrieve feedback")
            return error("Could not retrieve feedback.", 500)

    @app.get("/v1/feedback/<feedback_id>")
    def get_feedback(feedback_id):
        auth_error = require_api_key()
        if auth_error:
            return auth_error
        try:
            with connect_db() as db:
                row = db.execute(
                    "SELECT id, category, rating, message, created_at FROM feedback WHERE id = ?",
                    (feedback_id,),
                ).fetchone()
            if row is None:
                return error("Feedback not found.", 404)
            return jsonify(dict(row)), 200
        except sqlite3.Error:
            app.logger.exception("Could not retrieve feedback")
            return error("Could not retrieve feedback.", 500)

    return app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))