"""Check WRF at two lidar sites and classify Baltimore hours by ten-minute gaps.

Run the main notebook from code/. Times in CSV inputs are UTC.
Clock windows are used only for June. All speeds and speed errors use m/s.
"""
from argparse import ArgumentParser
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INDEX = ["station", "hour_utc"]
LEVELS = [91, 117, 195]


def profile_pairs(data):
    """Match new six-snapshot hourly means to the original 16 lidar gates."""
    pairs = pd.read_csv(data/"lidar_pairs.csv",parse_dates=["time"])
    pairs = pairs.rename(columns={"time":"hour_utc","nwf":"archived_wrf"})
    fields = ["time","site","height_m","wind_speed_ms"]
    raw = pd.concat([pd.read_csv(data/f"site_profiles_{ev}.csv",usecols=fields,parse_dates=["time"])
                     for ev in ("20250124","20250626")],ignore_index=True)
    raw["hour_utc"] = raw.time.dt.floor("h")
    raw["station"] = raw.site.replace({"AMF1":"M1"})
    raw["height"] = raw.height_m
    keys = ["station","hour_utc","height"]
    means = raw.groupby(keys).wind_speed_ms.agg(nwf="mean", n_snapshot="count").reset_index()
    return pairs.merge(means, on=keys, how="left", validate="one_to_one")


def hourly_pairs(data):
    """Rebuild the three core lidar levels from scans, then pair with WRF."""
    scans = pd.read_csv(data / "lidar_scans.csv", parse_dates=["time"])
    clean = scans.loc[scans.speed_ms.notna() & ~(scans.met_spr > 0)
                      & scans.duration_s.le(3600)].copy()
    clean["hour_utc"] = clean.time.dt.floor("h")
    clean["level"] = clean.height.round().astype(int)
    obs = clean.pivot_table(index=INDEX, columns="level", values="speed_ms")
    pairs = profile_pairs(data)
    wrf = pairs.loc[pairs.n_snapshot.eq(6)].copy()
    wrf["level"] = wrf.height.round().astype(int)
    model = wrf.pivot(index=INDEX, columns="level", values="nwf")[LEVELS]
    hourly = model.add_prefix("wrf_").join(obs.add_prefix("lidar_"))
    hourly["paired"] = hourly.notna().all(axis=1)
    hourly = hourly.reset_index()
    hourly["month"] = hourly.hour_utc.dt.month
    for source in ["lidar", "wrf"]:
        hourly[source + "_contrast"] = hourly[source + "_195"] - hourly[source + "_91"]
    hourly["error_117"] = hourly.wrf_117 - hourly.lidar_117
    hourly["error_contrast"] = hourly.wrf_contrast - hourly.lidar_contrast
    return hourly, clean, pairs


def statistics(rows, site, month, window):
    """Use the same paired hours for all reported measures within each group."""
    g = rows[rows.paired]
    x, y = g.lidar_contrast, g.wrf_contrast
    summary = dict(site=site, month=month, window=window, hours=len(rows), paired=len(g),
                   lidar_mean=x.mean(), wrf_mean=y.mean(), lidar_mean_abs=x.abs().mean(),
                   wrf_mean_abs=y.abs().mean(), lidar_ge_2=(x >= 2).sum(),
                   wrf_negative=(y < 0).sum(), wrf_negative_lidar_positive=((y < 0) & (x > 0)).sum(),
                   contrast_r=x.corr(y))
    for target in ["117", "contrast"]:
        error = g["error_" + target]
        summary["bias_" + target] = error.mean()
        summary["mae_" + target] = error.abs().mean()
        summary["rmse_" + target] = np.sqrt((error ** 2).mean())
    return summary


def event_and_window(hourly, clean):
    results = []
    for (site, month), rows in hourly.groupby(["station", "month"]):
        result = statistics(rows, site, month, "event")
        scans = clean[(clean.station == site) & (clean.hour_utc.dt.month == month)
                      & (clean.level == 117)]
        result["median_scan_uncertainty_117"] = scans.uncertainty_ms.median()
        results.append(result)
        if month == 6:
            mid = ((rows.hour_utc.dt.hour - 4) % 24).between(10, 19)
            results.append(statistics(rows[mid], site, month, "1000-1959 EDT"))
            results.append(statistics(rows[~mid], site, month, "2000-0959 EDT"))
    return pd.DataFrame(results)


def selected_hours(data, pairs, hourly):
    """Group M1 hours by each sign independently. One hour contains both signs."""
    ten = pd.read_csv(data / "rotor_winds_10min.csv", parse_dates=["time"])
    m1 = ten[(ten.site == "AMF1") & (ten.time.dt.month == 6)]
    count = m1.groupby(m1.time.dt.floor("h")).gap_ms.agg(
        positive=lambda g: g.ge(0.5).sum(), negative=lambda g: g.le(-0.5).sum())
    selected = count[(count.positive > 0) | (count.negative > 0)].copy()
    selected.index.name = "hour_utc"

    # These hours exclude the anomalous long scan. The archived hourly data
    # supply all 16 common heights, including gates above the reference rotor.
    rows = pairs[(pairs.station == "M1") & pairs.hour_utc.isin(selected.index) & pairs.paired]
    z = rows.pivot(index="hour_utc", columns="height", values=["nwf", "lidar"])
    clean = hourly[hourly.station == "M1"].set_index("hour_utc").loc[selected.index]
    for field, source in [("nwf", "wrf"), ("lidar", "lidar")]:
        profile = z[field].sort_index(axis=1)
        selected[source + "_peak_m"] = profile.idxmax(axis=1)
        core = clean[[source + "_" + str(h) for h in LEVELS]]
        np.testing.assert_allclose(profile.iloc[:, [0, 1, 4]], core, atol=0.0001)
    selected = selected.join(clean.filter(regex="^(wrf|lidar)_"))
    selected["paired_levels"] = z.nwf.notna().sum(axis=1)
    summary = []
    for sign in ["positive", "negative"]:
        g = selected[selected[sign] > 0]
        w = g.wrf_peak_m.between(38, 200)
        l = g.lidar_peak_m.between(38, 200)
        summary.append(dict(group=sign, hours=len(g), snapshots=g[sign].sum(),
                            both_signs=((g.positive > 0) & (g.negative > 0)).sum(),
                            common_gates=g.paired_levels.min(),
                            wrf_peak_inside=w.sum(), lidar_peak_inside=l.sum(),
                            both_inside=(w & l).sum(), both_above=(~w & ~l).sum(),
                            wrf_inside_lidar_above=(w & ~l).sum(),
                            wrf_above_lidar_inside=(~w & l).sum(),
                            wrf_median_peak_m=g.wrf_peak_m.median(),
                            lidar_median_peak_m=g.lidar_peak_m.median(),
                            wrf_negative_lidar_positive=((g.wrf_contrast < 0)
                                                         & (g.lidar_contrast > 0)).sum(),
                            **g.filter(regex=r"^(wrf|lidar)_(91|117|195|contrast)$").mean()))
    return selected.reset_index(), pd.DataFrame(summary)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--out", type=Path, default=ROOT / "results" / "tables")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    hours, scans, profiles = hourly_pairs(args.data)
    metrics = event_and_window(hours, scans)
    chosen, groups = selected_hours(args.out, profiles, hours)
    for name, table in [("hourly_pairs", hours), ("event_and_clock", metrics),
                        ("m1_selected_hours", chosen), ("m1_peak_comparison", groups)]:
        table.to_csv(args.out / (name + ".csv"), index=False, float_format="%.7f")
    print(metrics.round(3).to_string(index=False))
    print(groups.round(3).to_string(index=False))
    print("Hours in both groups (UTC)", chosen.loc[(chosen.positive > 0) &
          (chosen.negative > 0), "hour_utc"].tolist())
