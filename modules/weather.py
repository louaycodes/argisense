import openmeteo_requests
import requests_cache
import pandas as pd
from retry_requests import retry

def fetch_meteo(lat: float, lon: float, start: str, end: str) -> pd.DataFrame:
    cache_session = requests_cache.CachedSession('.cache', expire_after=-1)
    retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
    om = openmeteo_requests.Client(session=retry_session)

    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start,
        "end_date": end,
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum",
            "et0_fao_evapotranspiration",
        ],
        "timezone": "Africa/Tunis"
    }

    response = om.weather_api("https://archive-api.open-meteo.com/v1/archive", params=params)[0]
    daily = response.Daily()

    df = pd.DataFrame({
        "date":               pd.date_range(start=start, end=end, freq="D"),
        "temp_max_c":         daily.Variables(0).ValuesAsNumpy(),
        "temp_min_c":         daily.Variables(1).ValuesAsNumpy(),
        "precipitation_mm":   daily.Variables(2).ValuesAsNumpy(),
        "evapotranspiration": daily.Variables(3).ValuesAsNumpy(),
    })

    df["temp_moy_c"] = (df["temp_max_c"] + df["temp_min_c"]) / 2
    return df

if __name__ == "__main__":
    df = fetch_meteo(36.73, 9.18, "2024-03-01", "2024-05-31")
    print(df.head(10))
    print(f"\n{len(df)} jours récupérés")