import requests
import os

COINGECKO_API_KEY = os.getenv("COINGECKO_API_KEY")

def get_top_100():
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": 100,
        "page": 1,
        "x_cg_demo_api_key": COINGECKO_API_KEY  # NEW API KEY PARAM
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        return response.json()
    except Exception:
        return None
