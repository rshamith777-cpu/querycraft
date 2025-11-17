from flask import Blueprint, render_template, current_app
from flask_login import login_required, current_user

ui_bp = Blueprint("ui", __name__, template_folder="../templates", static_folder="../static")

@ui_bp.route("/home")
@login_required
def home():
    return render_template("home.html", user=current_user)

@ui_bp.route("/history")
@login_required
def history():
    return render_template("history.html", user=current_user)

@ui_bp.route("/settings")
@login_required
def settings():
    # show google api key presence (do not reveal the key)
    has_key = bool(current_app.config.get("GOOGLE_API_KEY"))
    return render_template("settings.html", user=current_user, has_key=has_key)

@ui_bp.route("/index_redirect")
def index_redirect():
    # used by app.index root
    return render_template("login.html")
