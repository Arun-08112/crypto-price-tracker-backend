import requests
import re

def get_crypto_price(symbol):
    """
    Fetch current price of a crypto symbol from CoinGecko API
    """
    try:
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={symbol}&vs_currencies=usd"
        response = requests.get(url, timeout=10)
        data = response.json()

        if symbol not in data:
            return None

        return data[symbol]["usd"]

    except Exception:
        return None


def validate_email(email):
    regex = r'^\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'
    return re.match(regex, email)
