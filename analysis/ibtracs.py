"""Past cyclones from IBTrACS (NOAA), North Indian Ocean file.
For this region the wind column (WMO_WIND) comes from IMD, 3-minute sustained, in knots."""
import csv
import os
import time
import urllib.request
from datetime import datetime
from pathlib import Path

from .tracks import KT_TO_KMH, distance_km

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)
CSV_FILE = DATA_DIR / "ibtracs_NI.csv"
URL = (
    "https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/"
    "v04r01/access/csv/ibtracs.NI.list.v04r01.csv"
)
MAX_AGE_DAYS = 30
FIRST_SEASON = 1990              # official North Indian Ocean data starts around here
MIN_KMH = 34 * KT_TO_KMH         # cyclonic storm strength (IMD: 34 knots)
NEAR_KM = 200                    # how close to an Odisha district counts as "affecting Odisha"

_cache = {}


def _download():
    temp = CSV_FILE.with_suffix(".tmp")
    request = urllib.request.Request(URL, headers={"User-Agent": "MeteonLabs/0.1"})
    with urllib.request.urlopen(request, timeout=120) as response, open(temp, "wb") as out:
        while True:
            chunk = response.read(1 << 16)
            if not chunk:
                break
            out.write(chunk)
    os.replace(temp, CSV_FILE)


def nice_name(raw):
    raw = (raw or "").strip()
    return "Unnamed system" if raw.upper() in ("", "NOT_NAMED", "UNNAMED") else raw.title()


def load_storms():
    if "storms" in _cache:
        return _cache["storms"]

    old = (not CSV_FILE.exists()) or (time.time() - CSV_FILE.stat().st_mtime > MAX_AGE_DAYS * 86400)
    if old:
        try:
            _download()
        except Exception:
            if not CSV_FILE.exists():
                raise

    storms = {}
    with open(CSV_FILE, newline="", encoding="utf-8", errors="replace") as f:
        for row in csv.DictReader(f):
            try:
                season = int(row["SEASON"])
                when = datetime.strptime(row["ISO_TIME"].strip(), "%Y-%m-%d %H:%M:%S")
                lat, lon = float(row["LAT"]), float(row["LON"])
                knots = float(row["WMO_WIND"])
            except (ValueError, KeyError, TypeError):
                continue  # units row, blank cells, or a point without an IMD wind
            if season < FIRST_SEASON:
                continue
            storm = storms.setdefault(row["SID"], {"name": nice_name(row.get("NAME")), "season": season, "points": []})
            storm["points"].append((when, lat, lon, knots * KT_TO_KMH))
    for storm in storms.values():
        storm["points"].sort()
    _cache["storms"] = storms
    return storms


def _affects(storm, places):
    for _, la, lo, kmh in storm["points"]:
        if kmh < MIN_KMH or not (14 <= la <= 26 and 78 <= lo <= 91):
            continue
        if any(distance_km(la, lo, plat, plon) <= NEAR_KM for plat, plon in places):
            return True
    return False


def list_events(places):
    """Storms (newest first) that came within 200 km of an Odisha district at cyclonic-storm strength."""
    if "events" in _cache:
        return _cache["events"]
    events = []
    for sid, storm in load_storms().items():
        if _affects(storm, places):
            peak = round(max(p[3] for p in storm["points"]))
            events.append({"id": sid, "name": storm["name"], "season": storm["season"], "peakKmh": peak})
    events.sort(key=lambda e: (-e["season"], e["name"]))
    _cache["events"] = events
    return events


def get_storm(sid):
    return load_storms().get(sid)
