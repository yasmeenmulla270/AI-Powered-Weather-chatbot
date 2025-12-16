
import os
import requests
from dotenv import load_dotenv

load_dotenv()

def get_weather(city: str) -> str:
    """Get current weather for a city."""
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        return "Missing OPENWEATHER_API_KEY in your .env file."

    url = "http://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": api_key, "units": "metric"}
    try:
        response = requests.get(url, params=params, timeout=15)
    except requests.RequestException as e:
        return f"Network error while calling OpenWeather: {e}"

    if response.status_code == 200:
        data = response.json()
        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        hum = data["main"]["humidity"]
        print (f"Weather in {city}: {temp}°C, {desc}, Humidity: {hum}%")

    if response.status_code == 404:
        print( f"City not found: {city}")


get_weather("Nagpur")
