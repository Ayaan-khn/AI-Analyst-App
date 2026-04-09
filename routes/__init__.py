from flask import Flask

from .data_routes import data_bp
from .query_routes import query_bp
from .upload_routes import upload_bp


def register_blueprints(app: Flask) -> None:
    app.register_blueprint(upload_bp)
    app.register_blueprint(data_bp)
    app.register_blueprint(query_bp)
