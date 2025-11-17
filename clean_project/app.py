from flask import Flask
from config import Config
from extensions import db, login_manager
import os

def create_app():
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.from_object(Config)

    # init extensions
    db.init_app(app)
    login_manager.init_app(app)

    # create database tables if not exist
    with app.app_context():
        from models import user, query_history  # noqa: F401
        db.create_all()

    # register blueprints
    from routes.auth_routes import auth_bp
    from routes.ui_routes import ui_bp
    from routes.query_routes import query_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(ui_bp)
    app.register_blueprint(query_bp, url_prefix="/query")

    # root redirect to home
    @app.route("/")
    def index():
        return ui_bp.send_static_file("index_redirect")

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
