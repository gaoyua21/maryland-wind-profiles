"""Count native WRF mass levels by rotor band at the archived spinup time."""
from pathlib import Path
import numpy as np
import pandas as pd

folder = Path(__file__).resolve().parents[1] / "data" / "grid"
levels = pd.read_csv(folder / 'model_levels.csv')
times = pd.read_csv(folder / 'model_levels_sites.csv').set_index('site')['time_inside']
for site, group in levels.loc[levels.kind == 'mass'].groupby('site'):
    lower, upper = (38, 200) if site.startswith('AMF1') else (30, 270)
    edges = np.linspace(lower, upper, 11)
    counts, _ = np.histogram(group.height_agl_m, bins=edges)
    print(site, times[site], 'UTC', int(counts.sum()), 'mass levels in rotor')
    print('Counts from bottom to top:', counts.tolist())
