import requests

KENYAN_CITIES = [
    {"city": "Murang'a", "lat": -0.7167, "lon": 37.1500},
    {"city": "Nairobi", "lat": -1.2864, "lon": 36.8172},
    {"city": "Mombasa", "lat": -4.0435, "lon": 39.6682},
    {"city": "Kisumu", "lat": -0.0917, "lon": 34.7680},
    {"city": "Nakuru", "lat": -0.3031, "lon": 36.0800},
]

def extract_weather_data() -> list[dict]:
    """Fetches hourly weather forecast data for Kenyan towns from MET Norway API."""
    raw_records = []
    host = "api." + "met.no"
    path = "/weatherapi/locationforecast/2.0/compact"
    url = "https://" + host + path

    headers = {
        "User-Agent": "KenyaWeatherDataPipeline/1.0 (https://github.com)"
    }

    for loc in KENYAN_CITIES:
        params = {"lat": loc["lat"], "lon": loc["lon"]}
        response = requests.get(url, params=params, headers=headers, timeout=20)
        response.raise_for_status()
        data = response.json()
        data["city_name"] = loc["city"]
        data["lat"] = loc["lat"]
        data["lon"] = loc["lon"]
        raw_records.append(data)
        print(f"[EXTRACT] Fetched weather data for {loc['city']}")

    return raw_records
