import os
import requests
from dotenv import load_dotenv

load_dotenv()

WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")
CURRENCY_API_KEY = os.getenv("CURRENCY_API_KEY")


# --------------------------------
# TOOL 1: WEATHER API
# --------------------------------

def get_weather(city: str):

    if not WEATHER_API_KEY:
        return {"error": "Weather API key is missing."}

    url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "q": city,
        "appid": WEATHER_API_KEY,
        "units": "metric"
    }

    try:
        response = requests.get(
            url, params=params, timeout=15
        )
        response.raise_for_status()

        data = response.json()

        return {
            "city": data["name"],
            "country": data["sys"]["country"],
            "temperature": data["main"]["temp"],
            "feels_like": data["main"]["feels_like"],
            "humidity": data["main"]["humidity"],
            "weather": data["weather"][0]["description"],
            "wind_speed": data["wind"]["speed"]
        }

    except requests.RequestException as e:
        return {"error": f"Weather API error: {str(e)}"}


# --------------------------------
# TOOL 2: CURRENCY CONVERTER API
# --------------------------------

def convert_currency(
    amount: float,
    from_currency: str,
    to_currency: str
):

    if not CURRENCY_API_KEY:
        return {"error": "Currency API key is missing."}

    base = from_currency.upper()
    target = to_currency.upper()

    url = (
        f"https://v6.exchangerate-api.com/v6/"
        f"{CURRENCY_API_KEY}/latest/{base}"
    )

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()

        data = response.json()

        if data.get("result") != "success":
            return {"error": data.get("error-type", "Currency API failed")}

        rates = data["conversion_rates"]

        if target not in rates:
            return {"error": f"Unsupported currency: {target}"}

        rate = rates[target]
        converted_amount = amount * rate

        return {
            "amount": amount,
            "from_currency": base,
            "to_currency": target,
            "exchange_rate": rate,
            "converted_amount": round(converted_amount, 2)
        }

    except requests.RequestException as e:
        return {"error": f"Currency API error: {str(e)}"}