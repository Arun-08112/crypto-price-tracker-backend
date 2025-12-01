from flask import Blueprint, jsonify
from auth import token_required  

price_bp = Blueprint("price", __name__)

@price_bp.route("/price/bitcoin", methods=["GET"])
@token_required
def get_bitcoin_price(current_user):
    return jsonify({
        "symbol": "BTC",
        "price_usd": 30000 
    })
