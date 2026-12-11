from flask import Flask
from pathlib import Path
from .db import init_db

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "change-this-local-secret"
    app.config["DATABASE"] = str(Path(__file__).resolve().parents[1] / "data" / "crypto_tracker.db")
    init_db(app.config["DATABASE"])
    from .routes import bp
    app.register_blueprint(bp)
    return app
