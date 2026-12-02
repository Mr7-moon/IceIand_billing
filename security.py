"""Authentication, role checks and CSRF protection."""
import hmac
import secrets
from functools import wraps

from flask import abort, g, jsonify, redirect, request, session, url_for

from models import user as user_model

# Endpoints reachable without a full login
PUBLIC_ENDPOINTS = {"auth.login", "static"}
# Endpoints reachable while a forced password change is pending
PASSWORD_CHANGE_ENDPOINTS = {"auth.change_password", "auth.logout", "static"}


def _wants_json():
    return request.path.startswith("/api/")


def install(app):
    @app.before_request
    def load_user_and_check():
        if "csrf" not in session:
            session["csrf"] = secrets.token_hex(16)

        g.user = None
        user_id = session.get("user_id")
        if user_id:
            user = user_model.get_by_id(user_id)
            if user and user["is_active"]:
                g.user = user
            else:
                session.clear()
                session["csrf"] = secrets.token_hex(16)

        if request.method in ("POST", "PUT", "PATCH", "DELETE"):
            sent = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token", "")
            if not hmac.compare_digest(str(sent), session.get("csrf", "")):
                if _wants_json():
                    return jsonify(error="Session expired. Please reload the page."), 400
                abort(400, "Invalid or missing security token. Please go back, reload and try again.")

        endpoint = request.endpoint
        if endpoint in PUBLIC_ENDPOINTS or endpoint is None:
            return None
        if g.user is None:
            if _wants_json():
                return jsonify(error="Please sign in again."), 401
            return redirect(url_for("auth.login"))
        if g.user["must_change_password"] and endpoint not in PASSWORD_CHANGE_ENDPOINTS:
            if _wants_json():
                return jsonify(error="You must change your password first."), 403
            return redirect(url_for("auth.change_password"))
        return None

    @app.context_processor
    def inject_globals():
        return {"csrf_token": session.get("csrf", ""), "current_user": g.get("user")}


def admin_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if g.user is None or g.user["role"] != "admin":
            if _wants_json():
                return jsonify(error="Admin access required."), 403
            abort(403)
        return view(*args, **kwargs)

    return wrapper
