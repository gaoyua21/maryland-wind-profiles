"""Calculate the profile statistics discussed in sections 4a through 4e."""
from pathlib import Path
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parents[1]
data = root / "data"
out = root / "results" / "tables"
out.mkdir(parents=True, exist_ok=True)

# Reuse the ten midpoint heights and disk fractions exported by the PCWG calculation.
bands = pd.read_csv(out / "rotor_bands.csv")
turbines = pd.read_csv(data / "turbine_types.csv", index_col="turbine")
events = []
for case in ("20250124", "20250626"):
    profiles = pd.read_csv(data / f"site_profiles_{case}.csv", parse_dates=["time"])
    for site, rotor in [("AMF1", "onshore"), ("S3", "onshore"), ("Offshore", "offshore")]:
        t = turbines.loc[rotor]
        b = bands[bands.turbine == rotor].sort_values("band")
        w = b.share_of_disk.to_numpy()
        p = profiles[profiles.site == site].pivot(index="time", columns="height_m",
                                                  values="wind_speed_ms")
        v = np.array([np.interp(b.middle_m, p.columns, row) for row in p.to_numpy()])
        hub = p[t.hub_m].to_numpy()
        mean = v @ w
        cubic = w * v**3
        rews = np.cbrt(cubic.sum(axis=1))
        gap = rews - hub
        large = np.abs(gap) >= 0.5
        spread = np.ptp(v, axis=1)
        # The two-height speed increase at 10-min resolution differs from both
        # the ten-band range and the hourly comparison to observations.
        heights = p.columns.to_numpy()
        low, high = [np.abs(heights - z).argmin() for z in (91, 195)]
        rise = (p.iloc[:, high] - p.iloc[:, low]).to_numpy()
        # Contributions in percentage points use the same event denominator.
        pp = 100 * (rews**3 - hub**3) / (hub**3).sum()
        events.append(dict(case=case, site=site, profiles=len(p), large=large.sum(),
                           inside_1pct=(np.abs(gap) <= 0.01 * hub).sum(),
                           mean_hub_ms=hub.mean(), within_1pct_percent=100*(np.abs(gap) <= 0.01*hub).mean(),
                           hub_lt3=(hub < 3).sum(), hub_ge3=(hub >= 3).sum(),
                           large_hub_ge3=(large & (hub >= 3)).sum(),
                           range_median_ms=np.median(spread), range_max_ms=spread.max(),
                           negative_with_rise=((gap <= -0.5) & (rise > 0)).sum(),
                           rise_ge2=(rise >= 2).sum(), large_with_rise_ge2=(large & (rise >= 2)).sum(),
                           large_with_rise_lt2=(large & (rise < 2)).sum(),
                           range_le2=(spread <= 2).sum(), large_le2=(large & (spread <= 2)).sum(),
                           large_gt2=(large & (spread > 2)).sum(), mean_gap_ms=gap.mean(),
                           flux_change_pct=pp.sum(), below_cutoff_pp=pp[~large].sum(),
                           positive_large_pp=pp[gap >= 0.5].sum(),
                           negative_large_pp=pp[gap <= -0.5].sum()))
        if case == "20250626":
            peak = p.idxmax(axis=1)
            if site == "AMF1":
                high = np.argmax(np.abs(gap))
                other = np.arange(len(p)) != high
                match = np.argmin(np.where(other, np.abs(hub - hub[high]), np.inf))
                ix = [high, match, np.argmin(gap)]
                selected = pd.DataFrame({
                    "time_utc": p.index[ix], "hub_ms": hub[ix], "mean_ms": mean[ix],
                    "rews_ms": rews[ix], "gap_ms": gap[ix], "mean_minus_hub_ms": (mean-hub)[ix],
                    "rews_minus_mean_ms": (rews-mean)[ix], "flux_ratio": (rews[ix]/hub[ix])**3,
                    "fastest_m": peak.to_numpy()[ix], "bottom_band_ms": v[ix, 0],
                    "top_band_ms": v[ix, -1], "top_two_area_pct": w[-2:].sum() * 100,
                    "top_two_flux_pct": 100 * cubic[ix, -2:].sum(axis=1) / rews[ix]**3,
                    "lower_half_flux_pct": 100 * cubic[ix, :5].sum(axis=1) / rews[ix]**3,
                })

pd.DataFrame(events).to_csv(out/"event_stats.csv",index=False)
selected.to_csv(out/"m1_examples.csv",index=False)
