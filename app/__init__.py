import os

from flask import Flask

from . import admin, db, items


def create_app(**overrides):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY"),
        ADMIN_PIN=os.environ.get("ADMIN_PIN"),
        HIDE_AFTER_DAYS=int(os.environ.get("HIDE_AFTER_DAYS", 30)),
        DATABASE=db.DB_FILE,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    app.config.update(overrides)
    app.teardown_appcontext(db.close_db)
    app.register_blueprint(items.bp)
    app.register_blueprint(admin.bp)
    return app
