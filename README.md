# When Does Hub-Height Wind Speed Represent the Whole Rotor?

Yuan Gao · EN.530.637 Energy Meteorology · Johns Hopkins University

I compared hub-height wind speed with rotor-equivalent wind speed (REWS) in simulated profiles for Baltimore M1, Kent Island S3 and an offshore point near Maryland. During the 22–23 January 2025 cold snap, the two speeds differed by at least 0.5 m/s in fewer than 1% of profiles at each site. During the 22–26 June heat wave, the fraction ranged from 21.7% to 23.2%. At M1 the ranking changed when I counted agreement within 1% of hub-height wind speed.

[Run the three-site analysis](analysis/three_sites.ipynb) or [find the inputs and results](analysis/README.md). The calculation starts with 3,024 wind profiles. The six figures and three tables compare the two events, examine vertical wind shear and check the modeled wind at the heights observed by Doppler lidar.

![Mean WRF wind profiles at the three study locations during the January and June events](figures/Maryland_three_site_profiles.png)

## Where the data come from

- I used two Weather Research and Forecasting (WRF) Model version 4.8 simulations on a 1 km grid without wind turbines. High-Resolution Rapid Refresh fields supplied the initial and hourly lateral boundary conditions. The [two model configurations](analysis/config/) describe the runs. See [Dowell et al. (2022)](https://doi.org/10.1175/WAF-D-21-0151.1) for HRRR and [NCAR](https://www2.mmm.ucar.edu/wrf/site/physics_refs.html) for the WRF physics options.
- [Archived WRF profiles](analysis/data/) contain 24 sampled heights at each site every 10 minutes after 24 hours of spinup. The [turbine geometries](analysis/data/turbine_types.csv) set the rotor spans, 38–200 m at M1 and S3 and 30–270 m offshore. The offshore winds come from the WRF cell nearest the former US Wind buoy site. The archive contains no offshore measurements.
- [Shippert et al. (2022)](https://doi.org/10.5439/1178582), *dlprofwind4news.c1*, ARM Archive and ARM Data Center, provided the CoURAGE CRG M1 and S3 lidar retrievals for the 2025 events. The CSV files contain selected measurements and hourly averages derived from the ARM data, distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The lowest usable height was approximately 91 m. These data test the modeled wind profile over the observed range.
- The area weights and cubic mean use the [Power Curve Working Group implementation](analysis/vendor/SOURCE.md). Ten equal-height rotor segments represent different fractions of the rotor area. The notebook evaluates each WRF profile separately before aggregating the results.

## Reproduce the results

The analysis was tested on Linux with Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 and Matplotlib 3.10.8. Run the following commands from the project root.

```sh
python -m pip install -r requirements.txt
cd analysis
jupyter lab three_sites.ipynb
```

The saved plots and notebook images come from the Casper run. Fonts and spacing may vary when the plots are regenerated on another system.

Run the notebook in order from the `analysis/` directory. The [results](analysis/results/) include individual wind speeds, comparisons and sensitivity tests. [Figures](figures/) are available in PNG and PDF.

| Figure | Question | Output |
| --- | --- | --- |
| 1 | How do event mean WRF profiles differ? | [Mean profiles](figures/Maryland_three_site_profiles.pdf) |
| 2 | How often does the absolute difference reach 0.5 m/s? | [Time series](figures/gaps.pdf) |
| 3 | How do counts and signs vary by local hour? | [Hourly counts](figures/june_hour.pdf) |
| 4 | Why do two profiles with similar hub-height winds give different REWS values? | [Profiles and segment shares](figures/matched_profiles.pdf) |
| 5 | Does WRF capture the observed wind speed difference between 195 and 91 m? | [Paired hourly values](figures/lidar_check.pdf) |
| 6 | How do modeled and observed wind profiles compare in the selected hours? | [Baltimore profiles](figures/m1_profile_groups.pdf) |

For the 1% and 0.5 m/s comparisons at M1 with hub-height wind speed of at least 3 m/s, see [the two matched subsets](analysis/results/m1_hub_ge3.csv). The [peak height counts](analysis/results/june_peak_counts.csv) include both blade tips and identify the maxima at the upper tip separately.

## Earlier two-site analysis

The original notebooks under `code/` and inputs under `data/` document an earlier Baltimore and offshore comparison. The three-site analysis uses the files under `analysis/`. The optional spinup grid diagnostic is separate from the event analysis.

## Follow a calculation in the notebook

[Open the analysis](analysis/three_sites.ipynb) in Jupyter and run the sections in order. The saved outputs include examples from the archived data.

| Section | Question | Output |
|---|---|---|
| 1–2 | Which heights were saved, and where is the first segment center? | [Centers and interpolation brackets](analysis/results/first_centers.csv) |
| 4 | How much does the order of averaging matter? | [Two averages and counts](analysis/results/averaging_order.csv) |
| 6 | Does the fastest sampled wind lie inside the rotor? | [June counts by sign](analysis/results/june_peak_counts.csv) |
| 7 | Why can the gap be negative? | [Two terms of Eq. (4)](analysis/results/m1_gap_terms.csv) |
| 9 | Which scans give the four medians in Table 3? | [Scan counts and medians](analysis/results/scan_uncertainty_117.csv) |
| 9 | Where do the star coordinates and quadrant counts come from? | [Stars](analysis/results/figure5_stars.csv) and [quadrants](analysis/results/figure5_quadrants.csv) |
| 10 | What happens from 143 to 195 m in Figure 6? | [Changes with height](analysis/results/figure6_changes.csv) |
| 1–2 | Which two heights bracket each of the 20 segment centers? | [All interpolation brackets](analysis/results/center_brackets.csv) |
| 7 | When does cubic averaging reverse the sign? | [All 720 June M1 profiles](analysis/results/m1_june_gap_terms.csv) |
| 10 | Do the two groups in Figure 6 have opposite biases? | [Group and pooled contrasts](analysis/results/m1_group_contrasts.csv) |
