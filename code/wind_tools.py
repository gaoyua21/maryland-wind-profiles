"""Event windows, time labels and WRF file utilities for the Maryland wind profiles."""
import multiprocessing
from pathlib import Path

import pandas as pd

CASES = {  # run: first and last wrfout, UTC. The first SPINUP hours are spin-up and are left out everywhere
    "20250124": ("2025-01-21 00:00", "2025-01-24 00:00"),
    "20250626": ("2025-06-21 00:00", "2025-06-27 00:00"),
}
SPINUP = 24
EVENT_LABEL = {"20250124": "22-23 Jan 2025 cold snap", "20250626": "22-26 Jun 2025 heat dome"}
LOCAL = {"20250124": (-5, "EST"), "20250626": (-4, "EDT")}     # local time, hours from UTC
STEP = pd.Timedelta(minutes=10)     # the wrfout interval. Wind statistics use the samples t0 to t1 - STEP, six per hour
GRID = "lightgrey"


def window(case8):
    """Analysis window of a run, UTC: from the end of the spin-up to the last output hour. Wind statistics use
    t0 to t1 - STEP, so that every hour has six 10-minute samples."""
    first, last = CASES[case8]
    return pd.Timestamp(first) + pd.Timedelta(hours=SPINUP), pd.Timestamp(last)


def wrfout_time(path):
    """The time of a wrfout file, from its name wrfout_d01_YYYY-MM-DD_HH:MM:SS."""
    return pd.to_datetime(Path(path).name[11:], format="%Y-%m-%d_%H:%M:%S")


def parallel(func, items, workers):
    """func over the items in order, on `workers` processes when workers > 1 (forked, so it works inside a notebook)."""
    if workers <= 1:
        return [func(x) for x in items]
    with multiprocessing.get_context("fork").Pool(workers) as pool:
        return pool.map(func, items, chunksize=4)
