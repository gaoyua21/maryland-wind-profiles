"""
wind_tools.py - shared functions of the four wind profile notebooks: check_model_heights, prepare_lidar_hours,
extract_site_winds and compare_wind_profiles.

The model runs are WRF 4.8 runs with no wind turbines, one for the January 2025 cold snap and one for the June 2025
heat dome, with output every 10 minutes. The wind at a height is the model-level wind speed interpolated linearly in
height above ground. A value that is not finite is a missing value everywhere: left out of means, counted, never
replaced by zero.
"""
import multiprocessing
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.dates as mdates
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter

# ------------------------------------------------------------------------------------------------- the events
CASES = {  # run: first and last hourly wrfout, UTC. The first SPINUP hours are spin-up and are left out everywhere
    "20250124": ("2025-01-21 00:00", "2025-01-24 00:00"),
    "20250626": ("2025-06-21 00:00", "2025-06-27 00:00"),
}
SPINUP = 24
EVENT_LABEL = {"20250124": "22-23 Jan 2025 cold snap", "20250626": "22-26 Jun 2025 heat dome"}
LOCAL = {"20250124": (-5, "EST"), "20250626": (-4, "EDT")}     # local time, hours from UTC
STEP = pd.Timedelta(minutes=10)     # the wrfout interval. Wind statistics use the samples t0 to t1 - STEP, six per hour
TURBINES = {"onshore": dict(nominal_mw=6.0, hub_m=119.0, diameter_m=162.0),        # the two turbine sizes that mark the heights of interest
            "offshore": dict(nominal_mw=15.0, hub_m=150.0, diameter_m=240.0)}
HUB = {name: t["hub_m"] for name, t in TURBINES.items()}     # m above ground
HUB_HEIGHTS = list(HUB.values())


def window(case8):
    """Analysis window of a run, UTC: from the end of the spin-up to the last output hour. Wind statistics use
    t0 to t1 - STEP, so that every hour has six 10-minute samples."""
    first, last = CASES[case8]
    return pd.Timestamp(first) + pd.Timedelta(hours=SPINUP), pd.Timestamp(last)


# ------------------------------------------------------------------------------------------------- wrfout
# netCDF4 and wrf-python are imported inside the functions that read wrfout files, so compare_wind_profiles runs without them
def wrfout_time(path):
    """The time of a wrfout file, from its name wrfout_d01_YYYY-MM-DD_HH:MM:SS."""
    return pd.to_datetime(Path(path).name[11:], format="%Y-%m-%d_%H:%M:%S")


def parallel(func, items, workers):
    """func over the items in order, on `workers` processes when workers > 1 (forked, so it works inside a notebook)."""
    if workers <= 1:
        return [func(x) for x in items]
    with multiprocessing.get_context("fork").Pool(workers) as pool:
        return pool.map(func, items, chunksize=4)


def column_levels(path, lat, lon):
    """The model levels of the grid column nearest to a site, from one wrfout: the mass levels (height_agl) and the
    interfaces (zstag) in m above the model terrain with their eta values (ZNU, ZNW), and the cell, its coordinates,
    its terrain height, its land mask and the time written inside the file."""
    import wrf
    from netCDF4 import Dataset, chartostring
    with Dataset(path) as nc:
        x, y = (int(v) for v in wrf.ll_to_xy(nc, lat, lon, meta=False))
        ny, nx = nc["XLAT"].shape[1:]
        if not (0 <= x < nx and 0 <= y < ny):                     # ll_to_xy does not check this itself
            raise ValueError(f"site {lat}, {lon} is outside the grid: x={x}, y={y}")
        mass = np.ma.filled(wrf.getvar(nc, "height_agl", meta=False), np.nan)[:, y, x]        # a masked level becomes NaN
        interface = np.ma.filled(wrf.getvar(nc, "zstag", msl=False, meta=False), np.nan)[:, y, x]
        return dict(x=x, y=y, grid_lat=float(nc["XLAT"][0, y, x]), grid_lon=float(nc["XLONG"][0, y, x]),
                    hgt_m=float(nc["HGT"][0, y, x]), land=float(nc["LANDMASK"][0, y, x]), mass=mass, interface=interface,
                    znu=np.array(nc["ZNU"][0]), znw=np.array(nc["ZNW"][0]),
                    time_inside=pd.Timestamp(str(chartostring(nc["Times"][:])[0]).replace("_", " ")))


def site_wind(path, sites, heights):
    """Wind speed and the earth-relative u and v (m/s) at the heights above ground of the grid column nearest to
    each site, from one wrfout: the model-level values of that column interpolated linearly in height.
    sites: {name: (lat, lon)}. Returns {name: (speed, u, v)}, each (height,) float32."""
    import wrf
    from netCDF4 import Dataset
    out = {}
    with Dataset(path) as nc:
        z = np.ma.filled(wrf.getvar(nc, "height_agl", units="m", meta=False), np.nan)
        wspd = np.ma.filled(wrf.getvar(nc, "wspd_wdir", units="m s-1", meta=False)[0], np.nan)
        uv = np.ma.filled(wrf.getvar(nc, "uvmet", units="m s-1", meta=False), np.nan)
        for name, (lat, lon) in sites.items():
            x, y = (int(v) for v in wrf.ll_to_xy(nc, lat, lon, meta=False))
            out[name] = tuple(np.interp(heights, z[:, y, x], f[:, y, x]).astype("float32") for f in (wspd, uv[0], uv[1]))
    return out


# ------------------------------------------------------------------------------------------------- tables
def read_stress_hours(path):
    """data/stress_hours.csv -> DataFrame indexed by the hour beginning (UTC) with the event column."""
    return pd.read_csv(path, parse_dates=["time_utc", "time_ept"], dtype={"event": str}).set_index("time_utc")


def cached(path, make):
    """The csv file if it exists, else make() written there: a DataFrame with a time index."""
    path = Path(path)
    if not path.exists():
        make().to_csv(path)
    return pd.read_csv(path, index_col=0, parse_dates=True)


# ------------------------------------------------------------------------------------------------- figures
COLORS = {"onshore": "tab:orange", "offshore": "tab:blue", "STRESS": "gold"}
LABELS = {"STRESS": "Stress hours"}
GRID = "lightgrey"


def tick_step(t0, t1):
    """Hours between the time ticks of a window: 3, 6 or 12."""
    hours = (pd.Timestamp(t1) - pd.Timestamp(t0)) / pd.Timedelta(hours=1)
    return 3 if hours <= 24 else 6 if hours <= 48 else 12


def utc_axis(ax, t0, t1):
    """x axis in UTC from t0 to t1, the date on the first and the last tick."""
    t0, t1 = pd.Timestamp(t0), pd.Timestamp(t1)

    def tick(x, pos):
        t = pd.Timestamp(mdates.num2date(x)).tz_localize(None).round("min")
        return f"{t:%H}\n{t:%d %b}" if t in (t0, t1) else f"{t:%H}"
    ax.set_xlim(t0, t1)
    ax.xaxis.set_major_locator(mdates.HourLocator(byhour=range(0, 24, tick_step(t0, t1))))
    ax.xaxis.set_major_formatter(FuncFormatter(tick))
    ax.set_xlabel("UTC")


def local_axis(ax, case8, t0, t1):
    """A second x axis on top in local time (EST or EDT), ticks at the same spacing as the UTC axis."""
    off, name = LOCAL[case8]
    top = ax.secondary_xaxis("top", functions=(lambda x: x + off / 24.0, lambda x: x - off / 24.0))
    top.xaxis.set_major_locator(mdates.HourLocator(byhour=range(0, 24, tick_step(t0, t1))))
    top.xaxis.set_major_formatter(mdates.DateFormatter("%H"))
    top.set_xlabel(f"{name} (UTC {off:+d} h)")
    return top


def shade_hours(ax, hours):
    """Yellow background on the given hours (hour beginning): the stress hours of an event."""
    for h in hours:
        ax.axvspan(h, h + pd.Timedelta(hours=1), color=COLORS["STRESS"], alpha=0.45, lw=0)


def stress_patch():
    """Legend entry of the yellow background."""
    return Patch(color=COLORS["STRESS"], alpha=0.45, label=LABELS["STRESS"])
