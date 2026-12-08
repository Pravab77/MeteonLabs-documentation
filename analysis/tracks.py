import math
from datetime import datetime, timedelta

KT_TO_KMH = 1.852
RMW_KM = 35.0    # ASSUMED radius of maximum wind. Track tables do not give it.
HOLLAND_B = 1.5  # shape of the wind profile (typical values are 1 to 2.5)

# Built-in IMD best track for Cyclone Fani (RSMC New Delhi report), used if the IBTrACS download is not available.
# Each point: (time UTC, latitude, longitude, max sustained wind in knots)
_FANI = [
    ("2019-05-02T00:00", 15.9, 84.5, 105), ("2019-05-02T03:00", 16.2, 84.6, 105),
    ("2019-05-02T06:00", 16.7, 84.8, 110), ("2019-05-02T09:00", 17.1, 84.8, 115),
    ("2019-05-02T12:00", 17.5, 84.8, 115), ("2019-05-02T15:00", 17.8, 84.9, 115),
    ("2019-05-02T18:00", 18.2, 85.0, 115), ("2019-05-02T21:00", 18.6, 85.2, 115),
    ("2019-05-03T00:00", 19.1, 85.5, 105), ("2019-05-03T03:00", 19.6, 85.7, 100),
    ("2019-05-03T06:00", 20.2, 85.9, 85), ("2019-05-03T09:00", 20.5, 86.0, 75),
    ("2019-05-03T12:00", 21.1, 86.5, 70), ("2019-05-03T15:00", 21.5, 86.7, 60),
    ("2019-05-03T18:00", 21.9, 87.1, 55), ("2019-05-03T21:00", 22.5, 87.9, 50),
    ("2019-05-04T00:00", 23.1, 88.2, 40), ("2019-05-04T03:00", 23.6, 88.8, 30),
    ("2019-05-04T06:00", 24.3, 89.3, 25),
]

FANI = {
    "name": "Cyclone Fani (2019)",
    "note": "Reported at landfall (3 May 2019 near Puri): 175 to 185 km/h, gusting to 205 km/h (IMD).",
    "points": [(datetime.fromisoformat(t), la, lo, kt * KT_TO_KMH) for t, la, lo, kt in _FANI],
}


def distance_km(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dlat, dlon = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlon / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(a))


def wind_at_distance(vmax_kmh, r_km):
    """Holland (1980) style profile: peaks at RMW_KM and falls off with distance."""
    r = max(r_km, 1.0)
    x = (RMW_KM / r) ** HOLLAND_B
    return vmax_kmh * math.sqrt(x * math.exp(1 - x))


def _steps(points, minutes=10):
    """Walk along the track in small time steps (straight lines between track points)."""
    for (t0, la0, lo0, v0), (t1, la1, lo1, v1) in zip(points, points[1:]):
        seconds = (t1 - t0).total_seconds()
        if seconds <= 0:
            continue
        if seconds > 12 * 3600:   # a long gap: do not guess, use the first point only
            yield t0, la0, lo0, v0
            continue
        n = max(1, int(seconds // (minutes * 60)))
        for i in range(n):
            f = i / n
            yield t0 + timedelta(minutes=minutes * i), la0 + f * (la1 - la0), lo0 + f * (lo1 - lo0), v0 + f * (v1 - v0)
    yield points[-1]


def track_wind(lat, lon, points):
    """Peak sustained wind (km/h) at a place for a storm track.
    Returns (peak_kmh, time_ist_text, closest_km)."""
    best_wind, best_time, closest = 0.0, None, 1e9
    for t, la, lo, vmax in _steps(points):
        r = distance_km(lat, lon, la, lo)
        closest = min(closest, r)
        w = wind_at_distance(vmax, r)
        if w > best_wind:
            best_wind, best_time = w, t
    when = best_time + timedelta(hours=5, minutes=30) if best_time else None  # UTC to IST
    return round(best_wind), (when.strftime("%d %b %Y, %H:%M") if when else "-"), round(closest)
