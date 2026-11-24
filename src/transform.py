import pandas as pd

def transform_weather_data(raw_records: list[dict]) -> pd.DataFrame:
    """Transforms raw MET Norway JSON payloads into a clean DataFrame."""
    rows = []

    for record in raw_records:
        timeseries = record["properties"]["timeseries"][:24]  # Next 24 hours
        for entry in timeseries:
            instant = entry["data"]["instant"]["details"]
            next_1h = entry["data"].get("next_1_hours", {}).get("details", {})

            rows.append({
                "CITY": record["city_name"],
                "LATITUDE": record["lat"],
                "LONGITUDE": record["lon"],
                "OBSERVATION_TIME": pd.to_datetime(entry["time"]).tz_convert("Africa/Nairobi").tz_localize(None),
                "TEMPERATURE_C": instant.get("air_temperature"),
                "HUMIDITY_PCT": instant.get("relative_humidity"),
                "RAIN_MM": next_1h.get("precipitation_amount", 0.0),
                "WIND_SPEED_KMH": round(instant.get("wind_speed", 0.0) * 3.6, 2),
            })

    df = pd.DataFrame(rows)
    df.dropna(subset=["TEMPERATURE_C"], inplace=True)
    print(f"[TRANSFORM] Cleaned {len(df)} hourly weather records (EAT).")
    return df
