"""
Flask Application Factory
"""

import os
from flask import Flask
from flask_session import Session


def create_app():
    app = Flask(__name__)

    # Core config
    app.config["SECRET_KEY"] = os.environ.get(
        "FLASK_SECRET_KEY", "dev-secret-key-change-in-production"
    )
    app.config["SESSION_TYPE"] = "filesystem"
    app.config["SESSION_FILE_DIR"] = os.path.join(os.path.dirname(__file__), ".flask_session")
    app.config["SESSION_PERMANENT"] = False
    app.config["MAX_CONTENT_LENGTH"] = int(
        os.environ.get("MAX_CONTENT_LENGTH", 16 * 1024 * 1024)
    )
    app.config["UPLOAD_FOLDER"] = os.path.join(
        os.path.dirname(__file__), os.environ.get("UPLOAD_FOLDER", "uploads")
    )

    # Ensure directories exist
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.config["SESSION_FILE_DIR"], exist_ok=True)

    # Server-side sessions
    Session(app)

    # Register blueprints
    from app.routes.main import main_bp
    from app.routes.interview import interview_bp
    from app.routes.resume import resume_bp
    from app.routes.api import api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(interview_bp, url_prefix="/interview")
    app.register_blueprint(resume_bp, url_prefix="/resume")
    app.register_blueprint(api_bp, url_prefix="/api")

    return app
