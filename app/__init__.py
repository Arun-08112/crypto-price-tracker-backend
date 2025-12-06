# __init__.py
from flask import Flask
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# import blueprints inside factory to avoid circular issues in complex apps
def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = "your-secret-key"
    app.config["JWT_EXP_DELTA_SECONDS"] = 3600

    # CORS applied to all /api/* routes
    CORS(app, resources={r"/api/*": {"origins": "http://localhost:3000"}}, supports_credentials=True)

    limiter = Limiter(key_func=get_remote_address, default_limits=["100 per hour"])
    limiter.init_app(app)

    # Import blueprints after app config to prevent circular imports in larger projects
    from .routes import crypto_bp
    from .auth import auth_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(crypto_bp, url_prefix="/api")

    return app
