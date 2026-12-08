import time
from pathlib import Path

import numpy as np
import xarray as xr
from ecmwf.opendata import Client

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)
GRIB_FILE = DATA_DIR / "wind_latest.grib2"
MAX_AGE_SECONDS = 6 * 3600  # download a fresh forecast after 6 hours


def _download():
    client = Client(source="ecmwf")
    client.retrieve(
        type="fc",
        step=list(range(0, 73, 6)),  # now, then every 6 hours up to 72 hours
        param=["10u", "10v"],
        target=str(GRIB_FILE),
    )


def load_wind_kmh():
    """Returns wind speed in km/h for every forecast step, plus the forecast start time."""
    too_old = (not GRIB_FILE.exists()) or (time.time() - GRIB_FILE.stat().st_mtime > MAX_AGE_SECONDS)
    if too_old:
        _download()

    ds = xr.open_dataset(GRIB_FILE, engine="cfgrib")
    speed_ms = np.sqrt(ds["u10"] ** 2 + ds["v10"] ** 2)
    return speed_ms * 3.6, str(ds["time"].values)[:16]


def max_wind_near(speed_kmh, lat, lon):
    """Strongest forecast wind at the grid point nearest to (lat, lon)."""
    point = speed_kmh.sel(latitude=lat, longitude=lon, method="nearest")
    return round(float(point.max()), 1)
