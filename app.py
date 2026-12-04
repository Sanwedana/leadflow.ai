"""LeadFlow AI public site and authenticated lead dashboard."""

from functools import wraps
import hmac
import os
import secrets

from dotenv import load_dotenv
from flask import (
    Flask,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from database import create_database, get_all_leads, get_dashboard_stats, save_lead
from modules.chatbot import get_ai_response


load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")
if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY is missing from .env")

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("SESSION_COOKIE_SECURE", "false").lower() == "true",
)

ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
if not ADMIN_USERNAME or not ADMIN_PASSWORD:
    raise RuntimeError("ADMIN_USERNAME and ADMIN_PASSWORD must be set in .env")

create_database()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


def valid_csrf_token():
    expected = session.get("csrf_token", "")
    supplied = request.form.get("csrf_token", "")
    return bool(expected and supplied and hmac.compare_digest(expected, supplied))


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/submit-lead", methods=["POST"])
def submit_lead():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Please submit a valid enquiry."}), 400

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    phone = str(data.get("phone", "")).strip()
    query = str(data.get("query", "")).strip()
    if not name or not email:
        return jsonify({"error": "Name and email are required."}), 400
    if len(name) > 120 or len(email) > 254 or len(phone) > 60 or len(query) > 5000:
        return jsonify({"error": "One or more fields are too long."}), 400

    status = save_lead(name, email, phone, query)
    return jsonify({
        "message": "Your enquiry has been submitted successfully!",
        "status": status,
    })


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True)
    question = str(data.get("message", "")).strip() if isinstance(data, dict) else ""
    if not question:
        return jsonify({"error": "Please enter a message."}), 400
    if len(question) > 4000:
        return jsonify({"error": "Please keep messages under 4,000 characters."}), 400
    return jsonify({"response": get_ai_response(question)})


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("admin_logged_in"):
        return redirect(url_for("admin"))

    if request.method == "POST":
        if not valid_csrf_token():
            flash("Your sign-in form expired. Please try again.")
            return redirect(url_for("login"))

        username = request.form.get("username", "")
        password = request.form.get("password", "")
        valid_username = hmac.compare_digest(
            username.encode("utf-8"), ADMIN_USERNAME.encode("utf-8")
        )
        valid_password = hmac.compare_digest(
            password.encode("utf-8"), ADMIN_PASSWORD.encode("utf-8")
        )
        if valid_username and valid_password:
            session.clear()
            session["admin_logged_in"] = True
            session["csrf_token"] = secrets.token_urlsafe(32)
            return redirect(url_for("admin"))

        flash("The username or password was incorrect.")
        return redirect(url_for("login"))

    session["csrf_token"] = secrets.token_urlsafe(32)
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    if not valid_csrf_token():
        flash("Your sign-out request could not be verified. Please try again.")
        return redirect(url_for("admin"))
    session.clear()
    return redirect(url_for("login"))


@app.route("/admin")
@login_required
def admin():
    return render_template(
        "admin.html",
        leads=get_all_leads(),
        stats=get_dashboard_stats(),
        csrf_token=session["csrf_token"],
    )


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
