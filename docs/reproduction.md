# Reproducing the Maryland wind profile analysis

Start with [three_sites.ipynb](../code/three_sites.ipynb) in the code folder. The [main README](../README.md) lists the installation and launch commands. The analysis was tested on Linux with Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0 and Matplotlib 3.10.8. The six archived figures were exported on Casper with Python 3.10.19 and Matplotlib 3.10.8.

## Inputs and timing

The [January profiles](../data/site_profiles_20250124.csv) cover 22–23 January 2025 UTC. The [June profiles](../data/site_profiles_20250626.csv) cover 22–26 June 2025 UTC. The dates in the filenames identify the model runs. Each site has 288 January profiles and 720 June profiles at ten-minute intervals. AMF1 denotes Baltimore M1, S3 denotes Kent Island and Offshore denotes the WRF point near the former US Wind buoy. Wind speeds are in m/s and heights are in metres above local ground.

[The extraction notebook](../code/extract_site_winds.ipynb) checks these files by default. It identifies the M1 and S3 cells from [lidar_sites.csv](../data/lidar_sites.csv) and the offshore cell from [model_levels_sites.csv](../data/grid/model_levels_sites.csv). Each profile includes the 16 lidar gate heights at M1 and eight additional heights of 40, 60, 80, 100, 119, 150, 200 and 250 m. These levels include both hubs and supply interpolation points below the first lidar gate. The main notebook interpolates the saved speeds to the ten segment centers of each rotor.

## Observations

The [scan table](../data/lidar_scans.csv) and [paired hourly profiles](../data/lidar_pairs.csv) derive from the ARM CoURAGE CRG M1 and S3 DLPROFWIND4NEWS c1 data product ([Shippert et al. 2022](https://doi.org/10.5439/1178582)). The analysis excludes scans with precipitation, missing speeds and one unusually long scan on 25 June. It retains the valid retrieval in the affected hour. Section 9 calculates the medians of the individual retrieval uncertainties near 117 m before matching hours. Figure 6 uses all 16 heights for the selected M1 hours.

The lowest observed wind is near 91 m. The lidar comparison can test the modeled winds over this part of the rotor. The full rotor calculation uses WRF. The power comparison refers to incoming wind power density.

## Where to find each calculation

| Paper item | Notebook section | Supporting files |
| --- | --- | --- |
| Table 1, locations and geometry | 1–2 | [Sites](../data/lidar_sites.csv), [turbine dimensions](../data/turbine_types.csv), [grid coordinates](../data/grid/model_levels_sites.csv) |
| Heights and area weights | 1–2 | [Coverage](../results/tables/coverage.csv), [rotor bands](../results/tables/rotor_bands.csv), [first centers](../results/tables/first_centers.csv), [all brackets](../results/tables/center_brackets.csv) |
| Figure 1 | 4 | [Profiles](../results/tables/site_profiles_summary.csv), [order of averaging](../results/tables/averaging_order.csv) |
| Figure 2 and Table 2 | 3, 5, 8 | [Every profile](../results/tables/rotor_winds_10min.csv), [event summary](../results/tables/event_summary.csv), [geometry swaps](../results/tables/rotor_swaps.csv), [M1 subset](../results/tables/m1_hub_ge3.csv) |
| Figure 3 | 5 | [Local clock hours](../results/tables/june_hour_counts.csv), [two windows](../results/tables/june_windows.csv), [1 AM EDT](../results/tables/m1_at_01_edt.csv) |
| Figure 4 and Eq. (4) | 7 | [Examples](../results/tables/m1_examples.csv), [two terms](../results/tables/m1_gap_terms.csv), [all June M1 profiles](../results/tables/m1_june_gap_terms.csv) |
| Heights of maximum speed | 6, 11 | [Peak heights](../results/tables/peak_heights.csv), [June counts](../results/tables/june_peak_counts.csv), [upper-tip cases](../results/tables/m1_tip_maxima.csv) |
| Incoming wind power density | 8 | [Event statistics](../results/tables/event_stats.csv) |
| Figure 5 and Table 3 | 9 | [Hourly pairs](../results/tables/hourly_pairs.csv), [errors](../results/tables/event_and_clock.csv), [scan uncertainty](../results/tables/scan_uncertainty_117.csv), [stars](../results/tables/figure5_stars.csv), [quadrants](../results/tables/figure5_quadrants.csv) |
| Figure 6 | 10–11 | [Selected hours](../results/tables/m1_selected_hours.csv), [mean profiles](../results/tables/m1_mean_profiles.csv), [peak comparison](../results/tables/m1_peak_comparison.csv), [changes with height](../results/tables/figure6_changes.csv), [contrasts](../results/tables/m1_group_contrasts.csv) |
| Reproducibility check | 12 | [Archived speeds](../data/reference/rotor_winds_10min.csv), [maximum absolute differences](../results/tables/maximum_absolute_difference.csv) |

The [PCWG source note](../code/vendor/SOURCE.md) explains the area calculation. Section 12 reads the archived speed table only after computing the results. The reference and the newly calculated ten-minute table share a filename but occupy separate directories.

## Optional steps using original files

The main analysis uses the distributed CSVs. The full model fields and raw ARM NetCDF files are separate downloads.

- With the original WRF output, follow the instructions at the top of the extraction notebook. Setting `READ_WRF = True` writes new profiles to `results/rebuilt_profiles/`.
- To rebuild the three-gate scan table, run `python code/extract_arm.py /path/to/ARM_download.zip` from the project root. The script writes `data/rebuilt/lidar_scans.csv`. The analysis keeps reading the distributed table until you replace it.
- Run `python code/grid_check.py` to count native mass levels at one archived spinup time. This diagnostic uses the [grid files](../data/grid/). All event statistics exclude spinup.
