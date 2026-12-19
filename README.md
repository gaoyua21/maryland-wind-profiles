# When Does Hub-Height Wind Speed Represent the Whole Rotor?

Yuan Gao · EN.530.637 Energy Meteorology · Johns Hopkins University

I compared hub-height wind speed with rotor-equivalent wind speed (REWS) at Baltimore M1, Kent Island S3 and a point offshore of Maryland. The Weather Research and Forecasting (WRF) Model supplied 3,024 wind profiles across two events in 2025. Doppler lidar provided an independent check of the modeled winds at M1 and S3.

**How often did the two speeds differ by at least 0.5 m/s?** During the 22–23 January cold snap, fewer than 1% of profiles met this threshold at each site. During the 22–26 June heat wave, 21.7% to 23.2% did. At Baltimore, the comparison changed when I measured agreement within 1% of hub speed. [See the counts and sensitivity tests](results/tables/event_summary.csv).

[Open the main notebook](code/three_sites.ipynb) · [Browse the figures](results/figures/) · [Find a calculation or data source](docs/reproduction.md)

![Mean simulated wind profiles at the three sites for January and June](results/figures/Maryland_three_site_profiles.png)

## Reproduce the analysis

The repository includes the wind profiles and lidar data used in the paper. To regenerate the six figures and 30 CSV files, download the whole repository, open a terminal in its root folder and run the following commands in a Python environment.

```sh
python -m pip install -r requirements.txt
cd code
jupyter lab three_sites.ipynb
```

Choose **Kernel → Restart Kernel and Run All Cells**. The notebook reads [data/](data/) and writes to [results/figures/](results/figures/) and [results/tables/](results/tables/). It checks the three sites and 24 heights before calculating REWS. The last section compares all 3,024 recalculated profiles with the archived wind speeds. See the [maximum absolute differences](results/tables/maximum_absolute_difference.csv).

I used the same 24 hours of spinup for each event. All event dates are in UTC. Figure 3 groups June profiles by eastern daylight time (UTC−4). The archived figures come from the Casper run. Fonts and spacing may vary when other systems render the figures.

## Figures and supporting tables

| Figure | Question | Data |
| --- | --- | --- |
| [1. Mean profiles](results/figures/Maryland_three_site_profiles.pdf) | Does averaging the winds first change REWS? | [Order of averaging](results/tables/averaging_order.csv) |
| [2. Signed differences](results/figures/gaps.pdf) | How often did the speeds differ by at least 0.5 m/s? | [Event counts](results/tables/event_summary.csv) |
| [3. June counts by hour](results/figures/june_hour.pdf) | When did the differences occur? | [Hourly counts](results/tables/june_hour_counts.csv) |
| [4. Baltimore profiles](results/figures/matched_profiles.pdf) | Why did comparable hub speeds give different REWS values? | [Examples and segment shares](results/tables/m1_examples.csv) |
| [5. WRF and lidar](results/figures/lidar_check.pdf) | How well did WRF capture the wind speed difference between 195 and 91 m? | [Matched hours](results/tables/hourly_pairs.csv) |
| [6. Baltimore profile groups](results/figures/m1_profile_groups.pdf) | How did the modeled and observed wind profiles differ in the selected hours? | [Group means](results/tables/m1_mean_profiles.csv) |

## Data and code sources

- I ran WRF 4.8 at 1 km grid spacing without turbines. The High-Resolution Rapid Refresh system supplied initial and hourly lateral boundary conditions. See [Dowell et al. (2022)](https://doi.org/10.1175/WAF-D-21-0151.1), the [WRF configurations](data/config/) and the [three-site extraction notebook](code/extract_site_winds.ipynb).
- The [rotor dimensions](data/turbine_types.csv) span 38–200 m at M1 and S3 and 30–270 m offshore. Offshore winds come from the model cell nearest the former US Wind buoy. Only M1 and S3 have lidar comparisons.
- [Shippert et al. (2022)](https://doi.org/10.5439/1178582), ARM Archive and ARM Data Center, provided CoURAGE CRG M1 and S3 DLPROFWIND4NEWS c1 retrievals. The repository contains selected measurements and derived hourly means under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- The [Power Curve Working Group implementation](code/vendor/SOURCE.md) provides the rotor area weights and cubic mean. The repository includes its [MIT license](code/vendor/LICENSE_PCWG.txt).
