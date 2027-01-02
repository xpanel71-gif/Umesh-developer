from flask import Flask, jsonify, request, send_from_directory
from pathlib import Path
import json
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
MESSAGES_FILE = DATA_DIR / "messages.json"

app = Flask(__name__, static_folder="static", static_url_path="/static")
app.config["JSON_AS_ASCII"] = False
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024  # 32 KB request limit

@app.get("/")
def home():
    return send_from_directory(BASE_DIR, "index.html")

@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "app": "Umesh Developer Portfolio"})

@app.post("/api/contact")
def contact():
    payload = request.get_json(silent=True) or {}
    name = str(payload.get("name", "")).strip()
    email = str(payload.get("email", "")).strip()
    message = str(payload.get("message", "")).strip()

    if not name or not email or not message:
        return jsonify({"ok": False, "error": "Please fill in all fields."}), 400
    if len(name) > 80 or len(email) > 160 or len(message) > 2000:
        return jsonify({"ok": False, "error": "One or more fields are too long."}), 400
    if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        return jsonify({"ok": False, "error": "Please enter a valid email address."}), 400

    messages = []
    if MESSAGES_FILE.exists():
        try:
            messages = json.loads(MESSAGES_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            messages = []

    messages.append({
        "name": name,
        "email": email,
        "message": message,
        "created_at": datetime.now(timezone.utc).isoformat()
    })
    MESSAGES_FILE.write_text(json.dumps(messages, ensure_ascii=False, indent=2), encoding="utf-8")
    return jsonify({"ok": True, "message": "Message received. Thanks for reaching out!"}), 201

if __name__ == "__main__":
    # Local development only. Use a production WSGI server when deploying.
    app.run(host="0.0.0.0", port= int(__import__("os").environ.get("PORT", "5000")), debug=False)
