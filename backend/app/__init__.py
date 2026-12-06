"""Flask application factory."""

from flask import Flask

from app.config import get_config
from app.extensions import db as _db  # aliased: the app.db subpackage shadows the name "db"


def create_app(config_name: str | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(get_config(config_name))

    _db.init_app(app)

    from app.api import register_blueprints

    register_blueprints(app)
    return app
