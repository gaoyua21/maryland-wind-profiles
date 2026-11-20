# Wind over Baltimore and off the Maryland coast

Yuan Gao · EN 530.637 Energy Meteorology · Johns Hopkins University

How did wind speed change with height over land and sea during the cold snap of January 22–23 and the heat dome of June 22–26, 2025? I compare two sites, Clifton Park in Baltimore and a point off Ocean City. At both sites, the Weather Research and Forecasting model (WRF) gives the wind every ten minutes. At the Baltimore site, also called AMF1, a laser instrument called a lidar measures the wind. Those measurements let me check the model over land.

## What the wind profiles show

Each dot shows the mean wind speed at one height. Farther right means faster wind. The black and green lines show the measured and modeled winds in Baltimore. The blue line shows the modeled wind offshore. At each height, all three lines use the same hours. The comparison starts at 91 m, the lowest height the lidar measures. The two dashed lines mark the turbine hubs at 119 and 150 m.

![Mean measured and modeled wind speeds at AMF1 and modeled wind speeds offshore, by height, in January and June](figures/compare_wind_profiles/fig_site_comparison.png)

At 116.91 m, the height closest to the onshore hub, the modeled offshore wind was faster than the modeled wind in Baltimore in both events. The blue line sits 2.53 m/s to the right of the green line in January and 0.69 m/s in June. In Baltimore, the model was faster than the lidar at that height. The green line sits 0.24 m/s to the right of the black line in January and 1.34 m/s in June. There were no offshore measurements in this comparison.

Electricity prices were high during some of those hours. The table labels an hour a *stress hour* when the real-time price in the DPL power zone fell in the highest tenth of prices over the local days of the event, including ties at the cutoff. At 116.91 m in the five January stress hours, WRF put the offshore wind 0.52 m/s below the Baltimore wind. In Baltimore, WRF was 1.76 m/s above the lidar mean. That places the offshore estimate 1.24 m/s above the same land measurement. In the ten paired June stress hours, WRF put the offshore wind 1.00 m/s above its Baltimore estimate. [Results at all 16 heights](data/table_site_comparison.csv)

## Where the data come from

The model winds come from two WRF 4.8 runs of my Maryland Eastern Shore study, one for each event. The grid spacing is 1 km and the model writes output every ten minutes. Initial and boundary conditions come from the High-Resolution Rapid Refresh (HRRR). The runs contain no wind turbines. The full output is on the NCAR GLADE file system in `/glade/work/yuan/MES/WRF_256/`, in the folders `20250124_NWF` and `20250626_NWF`. It is too large to store here, so this project keeps the winds at the two sites in `data/`.

The measurements come from the Doppler lidar of the ARM Mobile Facility at Clifton Park, the main site of the CoURAGE campaign. ARM calls the site CRG M1 and the data product `crgdlprofwind4newsM1.c1`. The data can be ordered from the [ARM CoURAGE page](https://www.arm.gov/capabilities/observatories/crg). The [ARM report DOE/SC-ARM-TR-148](https://www.arm.gov/publications/tech_reports/doe-sc-arm-tr-148.pdf) describes the product.

AMF1 is at 39.317 N, 76.586 W. The offshore point is at 38.353 N, 74.754 W, where US Wind kept a floating lidar buoy from 2021. The buoy has been removed, so there are no measurements there for these events.

## Read or run the analysis

Start with [Compare wind profiles](code/compare_wind_profiles.ipynb) to reproduce the main figure and the two comparison tables. To see the model winds across all 24 heights, including heights below the first lidar measurement, open [Extract site winds](code/extract_site_winds.ipynb). Both notebooks can use the files in this project.

| Data | What one row represents |
|---|---|
| [January model winds](data/site_profiles_20250124.csv) and [June model winds](data/site_profiles_20250626.csv) | Wind at one site and height at one ten-minute time step |
| [Lidar and model hours](data/lidar_pairs.csv) | The available lidar and model values at one station, height and hour |
| [Matched hours](data/site_pairs.csv) | Three wind speeds at one height during the same hour |
| [Mean speeds](data/table_site_comparison.csv) | The means at one height for all matched hours or the matched stress hours |

Open the notebooks in Jupyter with the kernel working in `code/`, alongside `wind_tools.py`. Compare wind profiles needs NumPy, pandas and Matplotlib. Extract site winds also needs netCDF4.

## Prepare the data again

For a fresh extraction, use a separate project copy with only `stress_hours.csv` in its `data/` folder. First run [Check model heights](code/check_model_heights.ipynb) to locate the sites and the model levels near each turbine hub. Next run [Prepare lidar hours](code/prepare_lidar_hours.ipynb) to estimate model speeds at the lidar heights and average the speeds by hour. Then run the two main notebooks, starting with [Extract site winds](code/extract_site_winds.ipynb). These steps need the full model and lidar inputs and wrf-python. Set the input folders in the first code cells.
