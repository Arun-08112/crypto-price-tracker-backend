# routes.py
from flask import Blueprint, jsonify
from .utils import get_top_100
from .auth import token_required

crypto_bp = Blueprint("crypto", __name__)


@crypto_bp.route("/coins/top100", methods=["GET"])
@token_required
def top_100(current_user):
    # You can access current_user (decoded token payload) here:
    # e.g. current_user.get("email")
    data = get_top_100()
    if not data:
        return jsonify({"error": "Unable to fetch data"}), 500
    return jsonify(data), 200
