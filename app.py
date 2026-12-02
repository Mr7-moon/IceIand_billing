"""ICE LAND Billing - Flask application factory and launcher."""
import os
import sys
import threading
import webbrowser

from flask import Flask, redirect, render_template, url_for, g

import config
from db import close_db, init_db
import security


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=config.SECRET_KEY,
        DB_PATH=config.DB_PATH,
        DEFAULT_ADMIN_USERNAME=config.DEFAULT_ADMIN_USERNAME,
        DEFAULT_ADMIN_PASSWORD=config.DEFAULT_ADMIN_PASSWORD,
        DEFAULT_COUNTER_USERNAME=config.DEFAULT_COUNTER_USERNAME,
        DEFAULT_COUNTER_PASSWORD=config.DEFAULT_COUNTER_PASSWORD,
        MIN_PASSWORD_LENGTH=config.MIN_PASSWORD_LENGTH,
        MAX_QTY=config.MAX_QTY,
        MAX_BILL_LINES=config.MAX_BILL_LINES,
        SEED_CSV=config.SEED_CSV,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=2 * 1024 * 1024,
    )
    if test_config:
        app.config.update(test_config)

    app.teardown_appcontext(close_db)
    security.install(app)

    from routes.auth import bp as auth_bp
    from routes.admin import bp as admin_bp
    from routes.billing import bp as billing_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(billing_bp)

    @app.template_filter("money")
    def money(value):
        return f"Rs. {int(value or 0):,}"

    @app.template_filter("num")
    def num(value):
        return f"{int(value or 0):,}"

    @app.route("/")
    def index():
        if g.user["role"] == "admin":
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("billing.billing_screen"))

    @app.errorhandler(403)
    def forbidden(_e):
        return render_template("error.html", code=403, message="You do not have permission to open this page."), 403

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("error.html", code=404, message="Page not found."), 404

    @app.errorhandler(400)
    def bad_request(e):
        return render_template("error.html", code=400, message=getattr(e, "description", "Bad request.")), 400

    with app.app_context():
        init_db()
    return app


def main():
    app = create_app()
    host, port = "127.0.0.1", int(os.environ.get("ICELAND_PORT", "5000"))
    url = f"http://{host}:{port}"
    print(f"ICE LAND Billing is running at {url}  (press Ctrl+C to stop)")
    if os.environ.get("ICELAND_NO_BROWSER") != "1":
        threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    try:
        from waitress import serve

        serve(app, host=host, port=port, threads=4)
    except ImportError:
        app.run(host=host, port=port, debug=False)


if __name__ == "__main__":
    sys.exit(main())
