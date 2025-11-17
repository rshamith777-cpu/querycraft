from flask import Blueprint, render_template, current_app, request, jsonify, redirect, url_for
from flask_login import login_required, current_user, logout_user
from extensions import db
from models.query_history import QueryHistory
from models.user import User
import os

ui_bp = Blueprint("ui", __name__, template_folder="../templates", static_folder="../static")

@ui_bp.route("/home")
@login_required
def home():
    return render_template("home.html", user=current_user)

@ui_bp.route("/history")
@login_required
def history():
    histories = QueryHistory.query.filter_by(user_id=current_user.id).order_by(QueryHistory.created_at.desc()).limit(200).all()
    return render_template("history.html", user=current_user, histories=histories)

@ui_bp.route("/settings", methods=["GET"])
@login_required
def settings():
    has_key = bool(current_app.config.get("GOOGLE_API_KEY"))
    return render_template("settings.html", user=current_user, has_key=has_key)

@ui_bp.route("/settings/get", methods=["GET"])
@login_required
def get_settings():
    # for UI to populate settings (do not expose API key)
    # Try to read default sample from .env or config
    default_sample = os.environ.get("DEFAULT_SAMPLE_SIZE") or "200"
    return jsonify({"default_sample": int(default_sample)}), 200

@ui_bp.route("/settings", methods=["POST"])
@login_required
def update_settings():
    """
    Updates settings:
    - google_key: writes to .env (development convenience)
    - default_sample: saved to .env as DEFAULT_SAMPLE_SIZE
    NOTE: writing to .env is fine for dev but not secure for prod.
    """
    google_key = request.form.get("google_key", "").strip()
    default_sample = request.form.get("default_sample", "").strip()
    theme = request.form.get("theme", "").strip()

    # update .env in project root
    env_path = os.path.join(os.getcwd(), ".env")
    env = {}
    # read existing
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as fh:
            for line in fh:
                if "=" in line:
                    k,v = line.strip().split("=",1)
                    env[k] = v

    if google_key:
        env["GOOGLE_API_KEY"] = google_key
        current_app.config["GOOGLE_API_KEY"] = google_key
    else:
        # if blank, remove key from env (do not expose)
        env.pop("GOOGLE_API_KEY", None)
        current_app.config["GOOGLE_API_KEY"] = ""

    if default_sample:
        env["DEFAULT_SAMPLE_SIZE"] = str(default_sample)

    # write back
    with open(env_path, "w", encoding="utf-8") as fh:
        for k,v in env.items():
            fh.write(f"{k}={v}\n")

    return redirect(url_for("ui.settings"))

@ui_bp.route("/settings/clear_history", methods=["POST"])
@login_required
def clear_history():
    # delete all query history for this user
    QueryHistory.query.filter_by(user_id=current_user.id).delete()
    db.session.commit()
    return jsonify({"message":"History cleared"}), 200

@ui_bp.route("/settings/delete_account", methods=["POST"])
@login_required
def delete_account():
    user_id = current_user.id
    # delete related histories
    QueryHistory.query.filter_by(user_id=user_id).delete()
    # delete user
    User.query.filter_by(id=user_id).delete()
    db.session.commit()
    logout_user()
    return jsonify({"message":"Account deleted"}), 200

@ui_bp.route("/index_redirect")
def index_redirect():
    return render_template("login.html")
