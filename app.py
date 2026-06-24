import os
from dotenv import load_dotenv
load_dotenv()

from flask import Flask
from db import db, init_db
from routes.views import views_bp
from routes.api import api_bp


def create_app() -> Flask:
    app = Flask(__name__, static_folder="static", template_folder="templates")

    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-key")
    app.config["HOTLIST_PROVIDER"] = os.getenv("HOTLIST_PROVIDER", "60s")
    app.config["SIXTYS_BASE_URL"] = os.getenv("SIXTYS_BASE_URL", "https://60s.viki.moe/v2")
    app.config["DAILYHOT_BASE_URL"] = os.getenv("DAILYHOT_BASE_URL", "http://localhost:6688")
    app.config["AGGREGATE_INTERVAL_MINUTES"] = int(os.getenv("AGGREGATE_INTERVAL_MINUTES", "45"))
    app.config["YOUTUBE_API_KEY"] = os.getenv("YOUTUBE_API_KEY", "")
    app.config["YOUTUBE_REGION"] = os.getenv("YOUTUBE_REGION", "US")
    app.config["ENABLE_XIAOHONGSHU"] = os.getenv("ENABLE_XIAOHONGSHU", "false").lower() == "true"
    app.config["AGGREGATE_TOKEN"] = os.getenv("AGGREGATE_TOKEN", "")

    init_db(app)

    app.register_blueprint(views_bp)
    app.register_blueprint(api_bp, url_prefix="/api")

    return app


if __name__ == "__main__":
    application = create_app()
    port = int(os.getenv("PORT", "3000"))
    debug = os.getenv("FLASK_ENV") == "development"
    application.run(host="0.0.0.0", port=port, debug=debug)
