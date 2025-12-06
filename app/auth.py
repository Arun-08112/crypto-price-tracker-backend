# auth.py
from flask import Blueprint, request, jsonify
import jwt
import datetime
import pyotp
import smtplib
import ssl
from functools import wraps

auth_bp = Blueprint("auth", __name__)

# Secret key - keep in env in production
SECRET_KEY = "MY_SUPER_SECRET_KEY"

STATIC_USER = {
    "email": "arunsachin1021@gmail.com",
    "password": "password0811",
   "2fa_secret": "JBSWY3DPEHPK3PXP"
}


# ---------------------------------------------
# TOKEN VERIFICATION DECORATOR
# ---------------------------------------------
def token_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        token = auth_header.replace("Bearer ", "").strip()

        if not token:
            return jsonify({"error": "Token missing"}), 401

        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401
        except Exception:
            return jsonify({"error": "Token decode error"}), 401

        return f(payload, *args, **kwargs)

    return wrapper


# ---------------------------------------------
# CREATE JWT TOKEN
# ---------------------------------------------
def create_jwt(user):
    token = jwt.encode(
        {
            "email": user["email"],
            "exp": datetime.datetime.utcnow() + datetime.timedelta(minutes=30),
        },
        SECRET_KEY,
        algorithm="HS256",
    )

    if isinstance(token, bytes):
        token = token.decode("utf-8")

    return token


# ---------------------------------------------
# SEND EMAIL FUNCTION
# ---------------------------------------------
def send_email(to_email, code):
    smtp_server = "smtp.gmail.com"
    port = 465
    sender_email = "arunsachin1021@gmail.com"
    password = "syjtvpinlurdbnnk"  # Gmail App Password

    message = f"""\
Subject: Your 2FA Code

Your login verification code is: {code}"""

    context = ssl.create_default_context()

    with smtplib.SMTP_SSL(smtp_server, port, context=context) as server:
        server.login(sender_email, password)
        server.sendmail(sender_email, to_email, message)


# ---------------------------------------------
# LOGIN ROUTE
# ---------------------------------------------
@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}

    if (
        data.get("email") != STATIC_USER["email"]
        or data.get("password") != STATIC_USER["password"]
    ):
        return jsonify({"error": "Invalid credentials"}), 401

    token = create_jwt(STATIC_USER)

    # Generate 2FA code
    totp = pyotp.TOTP(STATIC_USER["2fa_secret"])
    code = totp.now()

    try:
        send_email(STATIC_USER["email"], code)
    except Exception as e:
        return jsonify({"error": "Failed to send 2FA email", "details": str(e)}), 500

    return (
        jsonify(
            {
                "message": "Login success, 2FA code sent to email",
                "token": token,
                "2fa_required": True,
            }
        ),
        200,
    )


# ---------------------------------------------
# 2FA VERIFICATION ROUTE
# ---------------------------------------------
@auth_bp.route("/2fa-verify", methods=["POST"])
@token_required
def verify_otp(current_user):
    data = request.get_json() or {}
    code = data.get("code")

    if not code:
        return jsonify({"error": "Code is required"}), 400

    if current_user.get("email") != STATIC_USER["email"]:
        return jsonify({"error": "Token user mismatch"}), 401

    totp = pyotp.TOTP(STATIC_USER["2fa_secret"])

    # 🔥 Allow past + current window (fixes email delay)
    if not totp.verify(code, valid_window=1):
        return jsonify({"error": "Invalid code"}), 400

    return jsonify({"message": "2FA Verified Successfully!", "auth": True}), 200

