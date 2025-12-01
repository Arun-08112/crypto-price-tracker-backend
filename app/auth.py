from flask import Blueprint, request, jsonify, current_app
import jwt
import datetime
from functools import wraps

auth_bp = Blueprint('auth', __name__)

USERS_DB = {
    "test@example.com": {"password": "password123", "2fa_secret": "BASE32SECRET"}
}

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization', None)

        if not token:
            return jsonify({"error": "Token is missing"}), 401

        try:
            token = token.replace("Bearer ", "")
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=["HS256"])
            current_user = data['email']
        except Exception:
            return jsonify({"error": "Invalid or expired token"}), 401

        return f(current_user, *args, **kwargs)

    return decorated


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400

    if email not in USERS_DB or USERS_DB[email]["password"] != password:
        return jsonify({"error": "Invalid credentials"}), 401

    payload = {
        "email": email,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(
            seconds=current_app.config['JWT_EXP_DELTA_SECONDS']
        )
    }

    token = jwt.encode(payload, current_app.config['SECRET_KEY'], algorithm="HS256")

    return jsonify({"token": token})
