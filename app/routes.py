from flask import Blueprint, jsonify, request
from .utils import get_crypto_price
from .auth import token_required

crypto_bp = Blueprint("crypto", __name__)

@crypto_bp.route("/price/<symbol>", methods=["GET"])
@token_required
def price(current_user, symbol):
    """
    Protected endpoint to get crypto price
    """
    price = get_crypto_price(symbol.lower())
    if price is None:
        return jsonify({"error": "Invalid crypto symbol"}), 400
    return jsonify({"symbol": symbol.upper(), "price_usd": price})
