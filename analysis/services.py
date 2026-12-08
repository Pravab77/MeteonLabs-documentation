from .ecmwf import load_wind_kmh, max_wind_near
from .ibtracs import get_storm
from .tracks import FANI, RMW_KM, track_wind

# Approximate district headquarters (lat, lon)
DISTRICTS = {
    "angul": (20.84, 85.10),
    "balangir": (20.71, 83.49),
    "balasore": (21.49, 86.93),
    "bargarh": (21.33, 83.62),
    "bhadrak": (21.06, 86.50),
    "bhubaneswar": (20.30, 85.82),
    "boudh": (20.84, 84.32),
    "cuttack": (20.46, 85.88),
    "deogarh": (21.54, 84.73),
    "dhenkanal": (20.66, 85.60),
    "gajapati": (18.78, 84.09),
    "ganjam": (19.36, 84.98),
    "jagatsinghpur": (20.25, 86.17),
    "jajpur": (20.85, 86.33),
    "jharsuguda": (21.86, 84.01),
    "kalahandi": (19.91, 83.17),
    "kandhamal": (20.47, 84.23),
    "kendrapara": (20.50, 86.42),
    "keonjhar": (21.63, 85.58),
    "khordha": (20.18, 85.62),
    "koraput": (18.81, 82.71),
    "malkangiri": (18.35, 81.88),
    "mayurbhanj": (21.93, 86.72),
    "nabarangpur": (19.23, 82.55),
    "nayagarh": (20.13, 85.10),
    "nuapada": (20.81, 82.54),
    "puri": (19.81, 85.83),
    "rayagada": (19.17, 83.42),
    "sambalpur": (21.47, 83.97),
    "subarnapur": (20.83, 83.91),
    "sundargarh": (22.12, 84.04),
}


def empty_result():
    """Same shape the website expects. None means 'no data yet'."""
    return {
        "flood": {"areaKm2": None, "maxDepthM": None, "populationExposed": None, "roadsKm": None, "risk": None},
        "wind": {"maxKmh": None, "hazardScore": None, "buildingsExposed": None, "populationExposed": None, "risk": None},
        "surge": {"heightM": None, "areaKm2": None, "populationExposed": None, "peakTime": None, "risk": None},
    }


def wind_risk(kmh):
    """Starting thresholds loosely based on IMD cyclone wind classes. Not validated."""
    if kmh < 50:
        return "low"
    if kmh < 89:
        return "moderate"
    if kmh < 118:
        return "high"
    if kmh < 166:
        return "very-high"
    return "critical"


def wind_block(max_kmh):
    return {
        "maxKmh": max_kmh,
        "hazardScore": min(100, round(max_kmh / 200 * 100)),  # illustrative 0 to 100 scale
        "buildingsExposed": None,    # needs OpenStreetMap, added later
        "populationExposed": None,   # needs WorldPop, added later
        "risk": wind_risk(max_kmh),
    }


def get_track(event):
    """A past cyclone as {name, note, points}, or None if the id is unknown."""
    if event == "fani-2019":
        return FANI
    storm = get_storm(event)
    if storm is None:
        return None
    peak = round(max(p[3] for p in storm["points"]))
    return {
        "name": f"{storm['name']} ({storm['season']})",
        "note": f"IMD's best track gives this storm a peak intensity of {peak} km/h at its strongest point.",
        "points": storm["points"],
    }


def is_known_event(event):
    return event == "live" or get_track(event) is not None


def wind_analysis(district):
    """Live: ECMWF forecast for the next 72 hours."""
    lat, lon = DISTRICTS[district]
    speed, run_time = load_wind_kmh()
    return wind_block(max_wind_near(speed, lat, lon)), run_time


def track_wind_analysis(district, track):
    lat, lon = DISTRICTS[district]
    peak, when, closest = track_wind(lat, lon, track["points"])
    message = (
        f"{track['name']}: estimated peak sustained wind {peak} km/h near {district.title()} "
        f"at about {when} IST. The storm centre passed within {closest} km. {track['note']} "
        f"This is an estimate from the IMD best track and an assumed wind profile "
        f"(radius of maximum wind {RMW_KM:.0f} km), so treat it as approximate."
    )
    return wind_block(peak), message


def get_analysis(district, event):
    result = empty_result()

    try:
        if event == "live":
            wind, run_time = wind_analysis(district)
            result["wind"] = wind
            result["message"] = (
                f"Wind: ECMWF forecast from {run_time} UTC, strongest wind in the next 72 hours. "
                "Flood and storm surge are not connected yet."
            )
        else:
            wind, message = track_wind_analysis(district, get_track(event))
            result["wind"] = wind
            result["message"] = message + " Flood and storm surge are not connected yet."
    except Exception as err:  # keep the website working even if a data source is down
        result["message"] = f"Could not load the wind data right now ({err})."

    return result
