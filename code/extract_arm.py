from pathlib import Path
from zipfile import ZipFile
import pandas as pd
import numpy as np
from netCDF4 import Dataset

# Optional. From code/ run python extract_arm.py /path/to/your_ARM_download.zip
# Input filenames follow the CRG DLPROFWIND4NEWS level-c1 naming convention.
import sys
dest = Path(__file__).resolve().parents[1] / "data" / "rebuilt"
dest.mkdir(parents=True, exist_ok=True)
rows = []
dates = ['20250122', '20250123'] + [f'202506{d}' for d in range(22, 27)]
with ZipFile(sys.argv[1]) as archive:
    for name in sorted(archive.namelist()):
        if not name.endswith('.nc') or '__MAC' in name or name.split('.')[-3] not in dates:
            continue
        with Dataset('m', memory=archive.read(name)) as nc:
            time = pd.to_datetime(name.split('.')[-3]) + pd.to_timedelta(nc['time'][:].data, unit='s')
            for j in (0, 1, 4):
                rows.append(pd.DataFrame({
                    'time': time, 'station': nc.facility_id, 'serial': nc.serial_number,
                    'height': round(float(nc['height'][j]), 5),
                    'speed_ms': nc['wind_speed'][:, j].filled(np.nan),
                    'uncertainty_ms': nc['wind_speed_error'][:, j].filled(np.nan),
                    'duration_s': nc['scan_duration'][:].data, 'met_spr': nc['met_spr'][:].filled(np.nan)}))
s = pd.concat(rows).sort_values(['station', 'time', 'height'])
s.to_csv(dest/'lidar_scans.csv', index=False)
print(s.height.unique())
print(s[s.duration_s>60].to_string(index=False))
print(s[s.duration_s<60].duration_s.describe())
