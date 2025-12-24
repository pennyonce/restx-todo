from flask import Flask
from app import config, models


def create_app():
    app = Flask(__name__)
    app.config.from_object(config)

    from .exts import db, migrate, jwt, api
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    api.init_app(app)

    from app.schemas import ma
    ma.init_app(app)

    from app.resources import user, todos

    return app
