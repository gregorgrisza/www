import os
from pathlib import Path
from flask import Flask
from dotenv import load_dotenv

from .db import init_db
from .routes import bp


def create_app() -> Flask:
    load_dotenv()

    app = Flask(__name__, instance_relative_config=True)
    default_db = str(Path(__file__).resolve().parent.parent / "data" / "app.db")

    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY", "dev-secret-key-change-me"),
        DATABASE_PATH=os.getenv("DATABASE_PATH", default_db),
        AUTH_ENABLED=False,  # Hook for future authentication integration
        UPDATE_TIMEOUT=int(os.getenv("UPDATE_TIMEOUT_SECONDS", "3600")),
        MAX_ARTICLES=int(os.getenv("MAX_ARTICLES", "50")),
    )

    init_db(app.config["DATABASE_PATH"])
    app.register_blueprint(bp)
    return app
