import os
import secrets

from flask import Flask
# Refactor7
from flask import render_template
from flask_wtf.csrf import CSRFProtect

csrf = CSRFProtect()


def create_app(test_config=None):
    """Create and configure an instance of the Flask application."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        # store the database in the instance folder
        DATABASE=os.path.join(app.instance_path, "flaskr.sqlite"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=not app.debug,
    )

    if test_config is None:
        # load the instance config, if it exists, when not testing
        app.config.from_pyfile("config.py", silent=True)
        if "SECRET_KEY" in os.environ:
            app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
    else:
        # load the test config if passed in
        app.config.update(test_config)

    secret_key = app.config.get("SECRET_KEY")
    if app.config.get("TESTING"):
        if not secret_key:
            app.config["SECRET_KEY"] = secrets.token_hex(32)
        if test_config is None or "SESSION_COOKIE_SECURE" not in test_config:
            app.config["SESSION_COOKIE_SECURE"] = False
    elif not secret_key or not str(secret_key).strip() or secret_key == "dev":
        raise RuntimeError(
            "SECRET_KEY must be set to a strong, non-default value."
        )

    # ensure the instance folder exists
    os.makedirs(app.instance_path, exist_ok=True)

    csrf.init_app(app)

    # register the database commands
    from . import db

    db.init_app(app)

    # apply the blueprints to the app
    from . import auth
    from . import blog

    app.register_blueprint(auth.bp)
    app.register_blueprint(blog.bp)

    # Refactor7
    @app.errorhandler(403)
    def forbidden(error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template("errors/500.html"), 500

    return app
