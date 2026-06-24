from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def init_db(app: Flask) -> None:
    """Configure and initialise the database for the given app."""
    raw_url: str = app.config.get("DATABASE_URL") or "sqlite:///dev.db"

    # Convert Prisma-style file:./dev.db to SQLAlchemy sqlite:///dev.db
    if raw_url.startswith("file:"):
        path = raw_url[5:]          # strip "file:"
        if path.startswith("./"):
            path = path[2:]         # strip leading "./"
        raw_url = f"sqlite:///{path}"

    app.config["SQLALCHEMY_DATABASE_URI"] = raw_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    with app.app_context():
        db.create_all()
