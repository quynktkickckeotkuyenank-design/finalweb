"""ĐIỂM KHỞI ĐỘNG. PythonAnywhere WSGI: from app import app as application"""
import sys, secrets
from flask import Flask, request, session, abort
from markupsafe import Markup
import config
from database.db import init_app
def create_app():
    if not config.SECRET_KEY: print("CẢNH BÁO: chưa đặt SECRET_KEY", file=sys.stderr)
    app = Flask(__name__); app.secret_key = config.SECRET_KEY or "dev-only"
    app.config.update(MAX_CONTENT_LENGTH=12 * 1024 * 1024, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")
    init_app(app)
    from shop.routes import bp as c; from admin_panel.routes import bp as a; from routes.payment_routes import bp as p
    for b in (c, a, p): app.register_blueprint(b)
    @app.before_request
    def csrf():
        if request.method == "POST" and request.path != "/webhook/sepay":
            if not session.get("csrf") or request.form.get("csrf") != session["csrf"]: abort(400)
    app.jinja_env.globals["csrf"] = lambda: Markup('<input type="hidden" name="csrf" value="%s">' % session.setdefault("csrf", secrets.token_hex(16)))
    app.jinja_env.filters["vnd"] = lambda n: f"{int(n or 0):,}".replace(",", ".") + "đ"
    app.jinja_env.globals.update(SOCIAL=config.SOCIAL)
    return app
app = create_app()
if __name__ == "__main__": app.run(debug=True)
