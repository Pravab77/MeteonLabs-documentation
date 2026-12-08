import json
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from functools import lru_cache

ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"

# Past cyclones. "reported" is the landfall wind quoted by IMD and news reports (3-minute sustained).
PAST_EVENTS = {
    "fani-2019": {
        "name": "Cyclone Fani",
        "start": "2019-05-02",
        "end": "2019-05-04",
        "landfall": "3 May 2019 near Puri",
        "reported": "about 175 to 185 km/h",
    },
    "yaas-2021": {
        "name": "Cyclone Yaas",
        "start": "2021-05-25",
        "end": "2021-05-27",
        "landfall": "26 May 2021 on the north Odisha coast near Balasore",
        "reported": "about 130 to 140 km/h, gusts up to 155 km/h",
    },
    "phailin-2013": {
        "name": "Cyclone Phailin",
        "start": "2013-10-11",
        "end": "2013-10-13",
        "landfall": "12 Oct 2013 near Gopalpur",
        "reported": "about 200 km/h or more (sources differ)",
    },
}


def _fetch(params):
    url = ARCHIVE_URL + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.load(response)


@lru_cache(maxsize=256)
def event_wind(lat, lon, event):
    """Strongest hourly 10 m wind (km/h) from ERA5 near (lat, lon) during a past cyclone."""
    info = PAST_EVENTS[event]
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": info["start"],
        "end_date": info["end"],
        "hourly": "wind_speed_10m,wind_gusts_10m",
        "models": "era5",
        "wind_speed_unit": "kmh",
        "timezone": "Asia/Kolkata",
    }
    try:
        data = _fetch(params)
    except urllib.error.HTTPError:
        params.pop("models")  # try again with the service's default model choice
        data = _fetch(params)

    hourly = data["hourly"]
    pairs = [(s, t) for s, t in zip(hourly["wind_speed_10m"], hourly["time"]) if s is not None]
    if not pairs:
        raise ValueError("No wind data returned")
    max_speed, max_time = max(pairs)
    gusts = [g for g in hourly["wind_gusts_10m"] if g is not None]
    max_gust = round(max(gusts), 1) if gusts else None
    return round(max_speed, 1), max_time, max_gust


def describe_time(iso_text):
    return datetime.fromisoformat(iso_text).strftime("%d %b %Y, %H:%M")
