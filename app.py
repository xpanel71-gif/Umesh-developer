
from flask import (
    Flask, jsonify, request, send_from_directory,
    session, redirect, url_for, render_template_string
)
from pathlib import Path
from datetime import datetime, timezone
from functools import wraps
import json
import os
import hmac

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
MESSAGES_FILE = DATA_DIR / "messages.json"

app = Flask(__name__, static_folder="static", static_url_path="/static")
app.config["JSON_AS_ASCII"] = False
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024
app.secret_key = os.environ.get("SECRET_KEY", "")

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=True,
    PERMANENT_SESSION_LIFETIME=1800
)

def load_messages():
    if not MESSAGES_FILE.exists():
        return []
    try:
        data = json.loads(MESSAGES_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []

def admin_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("admin_login"))
        return func(*args, **kwargs)
    return wrapper

@app.get("/")
def home():
    return send_from_directory(BASE_DIR, "index.html")

@app.get("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "app": "Umesh Developer Portfolio"
    })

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

    messages = load_messages()
    messages.append({
        "name": name,
        "email": email,
        "message": message,
        "created_at": datetime.now(timezone.utc).isoformat()
    })

    MESSAGES_FILE.write_text(
        json.dumps(messages, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    return jsonify({
        "ok": True,
        "message": "Message received. Thanks for reaching out!"
    }), 201

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if not ADMIN_PASSWORD or not app.secret_key:
        return "Admin environment settings are missing.", 503

    error = ""

    if request.method == "POST":
        password = request.form.get("password", "")

        if hmac.compare_digest(password, ADMIN_PASSWORD):
            session.clear()
            session["admin_logged_in"] = True
            session.permanent = True
            return redirect(url_for("admin_dashboard"))

        error = "Incorrect password."

    return render_template_string("""
    <!doctype html>
    <html>
    <head>
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>Admin Login</title>
      <style>
        body {
          background:#080b14;color:#e8eaf0;
          font-family:Arial,sans-serif;
          display:grid;place-items:center;min-height:100vh;
          margin:0
        }
        form {
          background:#151a29;padding:30px;border-radius:18px;
          width:min(85%,340px);border:1px solid #22d3ee55
        }
        input,button {
          box-sizing:border-box;width:100%;padding:13px;
          margin-top:14px;border-radius:9px;border:0
        }
        button {background:#22d3ee;color:#07111a;font-weight:bold}
        .error {color:#ff8080}
      </style>
    </head>
    <body>
      <form method="post">
        <h2>Umesh Developer Admin</h2>
        <p>Private dashboard login</p>
        <input type="password" name="password"
          placeholder="Admin password" required>
        <button type="submit">Login</button>
        <p class="error">{{ error }}</p>
      </form>
    </body>
    </html>
    """, error=error)

@app.get("/admin")
@admin_required
def admin_dashboard():
    messages = list(reversed(load_messages()))

    return render_template_string("""
    <!doctype html>
    <html>
    <head>
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>Umesh Developer Admin</title>
      <style>
        body {
          background:#080b14;color:#e8eaf0;
          font-family:Arial,sans-serif;
          padding:20px;margin:0
        }
        .message {
          background:#151a29;border:1px solid #26334a;
          padding:18px;border-radius:14px;
          margin:15px 0;overflow-wrap:anywhere
        }
        a {color:#22d3ee}
        .date {color:#aab4c8;font-size:13px}
      </style>
    </head>
    <body>
      <h1>Admin Dashboard</h1>
      <p>Total messages: {{ messages|length }}</p>
      <p><a href="{{ url_for('admin_logout') }}">Logout</a></p>
      {% for item in messages %}
        <div class="message">
          <h3>{{ item.name }}</h3>
          <p>Email: {{ item.email }}</p>
          <p>{{ item.message }}</p>
          <p class="date">{{ item.created_at }}</p>
        </div>
      {% else %}
        <p>No messages received yet.</p>
      {% endfor %}
    </body>
    </html>
    """, messages=messages)

@app.get("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000")),
        debug=False
    )
