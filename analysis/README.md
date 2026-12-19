# Reproducing the Maryland rotor analysis

Run `three_sites.ipynb` from this directory. The paper can be compiled independently. For the analysis use Python 3.11 or later in a local environment with the packages listed in requirements.txt.

    python -m pip install -r requirements.txt
    jupyter lab three_sites.ipynb

Run the cells in order. Results go to results/ and ../figures/. The input files in data/ stay unchanged. The following optional diagnostic counts native model levels at one spinup time for M1 and the offshore point. It is separate from the analysis. No wind profiles from spinup enter the reported statistics.

    python grid/grid_check.py

## Data and provenance

The two site_profiles files in data/ are the three-site CSVs from the author's run of extract_site_winds. The run labels 20250124 and 20250626 correspond to the retained UTC periods 22–23 January and 22–26 June 2025. AMF1 denotes Baltimore M1. S3 is Kent Island. Offshore denotes the no-farm WRF column nearest the former US Wind buoy. All wind speeds are scalar speeds in m/s and heights are in metres above local ground.

The original course notebook compare_rotor_and_hub_winds supplied the PCWG functions and the time-series plotting method. The redistribution notice and Python 3 change are in vendor/SOURCE.md. The original three-site speed export in reference/ is read only after the analysis is complete. Each site's rotor winds and peak heights are calculated from its own vertical profiles. The two model configurations are in config/. The data set starts at the extracted profiles, so the full WRF fields and a new model run are unnecessary.

The paired hourly archive and the compact scan table derive from the ARM CoURAGE CRG M1 and S3 DLPROFWIND4NEWS c1 product (Shippert et al. 2022), DOI [10.5439/1178582](https://doi.org/10.5439/1178582). For Table 3 and Figure 5 the notebook calculates the hourly observations for the three gates from the scans. It removes the invalid long M1 scan on 25 June and retains the one valid scan in the hour beginning at 5:00 PM UTC. For Figure 6 the 16 observed levels come from the paired archive for selected M1 hours, which exclude the affected hour. The model means at those heights come directly from the new ten-minute profiles. The optional extract_arm.py script can rebuild the compact scan table from the original ARM NetCDF download.

## Saved heights and observations

The upstream extraction used the following two lines in the setup and height-selection cells, with the M1 gate heights read from the lidar table.

    FIXED = [40.0, 60.0, 80.0, 100.0, 119.0, 150.0, 200.0, 250.0]
    HEIGHTS = np.sort(np.concatenate([FIXED, gates]))

The S3 extraction reused the saved heights. The first section of the notebook recovers the two sets from the archived profiles and lidar heights. Each wind profile contains the scalar wind speed already interpolated to these 24 levels. Interpolation from these levels to the 10 segment centers is performed in this notebook.

The scan file in data/ preserves wind_speed_error as uncertainty_ms for each available retrieval at the three selected heights. In section 9, the table of scans is filtered before calculating medians at the gate nearest 117 m. The scan count is independent of how many hours remain after pairing with WRF.

## Finding each result

| Paper item | Calculation or output |
| --- | --- |
| Table 1 and section 2a | data/lidar_sites.csv, data/turbine_types.csv and the station coordinates in grid/model_levels_sites.csv |
| Section 3 | results/coverage.csv and results/rotor_bands.csv |
| Figure 1 and section 4a | results/site_profiles_summary.csv and results/averaging_order.csv |
| Figure 2 and Table 2 | results/rotor_winds_10min.csv and results/event_summary.csv |
| Sensitivity to geometry and thresholds | results/rotor_swaps.csv, results/event_summary.csv and results/m1_hub_ge3.csv |
| Figure 3 | results/june_hour_counts.csv, results/june_windows.csv and results/m1_at_01_edt.csv |
| Figure 4 | results/m1_examples.csv and the per-segment output of notebook section 7 |
| Section 4c | results/peak_heights.csv and results/june_peak_counts.csv from all 24 heights at each time |
| Section 4d | results/event_stats.csv, including contributions in percentage points |
| Figure 5 and Table 3 | results/hourly_pairs.csv and results/event_and_clock.csv |
| Figure 6 | results/m1_selected_hours.csv, results/m1_peak_comparison.csv and results/m1_mean_profiles.csv |
| Section 2b and Table 3 | results/scan_uncertainty_117.csv |
| Segment centers and two terms of Eq. (4) | results/first_centers.csv and results/m1_gap_terms.csv |
| Figure 5 starred hour and sign counts | results/figure5_stars.csv and results/figure5_quadrants.csv |
| Figure 6 changes with height | results/figure6_changes.csv |
| Section 3a, all saved heights around each center | [Bracketing heights](results/center_brackets.csv) |
| Section 4c, Eq. (4) applied to every June M1 snapshot | [Means and signed differences](results/m1_june_gap_terms.csv) |
| Section 4e, Figure 6, separate and pooled contrasts | [Contrasts and bias by group](results/m1_group_contrasts.csv) |
| Comparison with the original three-site speeds | results/maximum_absolute_difference.csv |

In the peak table, “hub faster” means REWS minus hub speed is at most −0.5 m/s. “Rotor faster” means the difference is at least +0.5 m/s. For each group, peak_inside counts the heights of maximum sampled wind that lie between the two blade tips, including either endpoint. The at_upper_tip column is the subset at the upper boundary. The analysis includes sampled levels above the rotor when identifying the maximum.

The 24 heights include levels above the rotor. The lowest segment centers are above 40 m. For the June S3 example use the unrounded data in averaging_order.csv. The mean of the ten-minute differences equals the mean of the ten-minute REWS values minus the mean hub speed. The REWS of the event mean profile is a separate calculation. Each profile contributes to the threshold count only once.

Notebook section 11 lists all June Baltimore profiles whose fastest archived wind occurs at the upper tip (results/m1_tip_maxima.csv). Section 4c gives the range of their signed differences. It also counts disagreements in the sign of the hourly contrast using results/hourly_pairs.csv and compares hourly peak heights using results/m1_selected_hours.csv. Section 12 compares all recalculated speeds with the earlier export.

For the M1 sensitivity test in notebook section 3, the rows of m1_hub_ge3.csv restrict both criteria to the same profiles with hub-height wind speed at least 3 m/s. The column within_1pct counts absolute differences at most 1% of hub-height wind speed. The column at_least_0p5 counts absolute differences of 0.5 m/s or more. The two criteria use different scales. Table 2 uses all profiles.

Panel (c) of Figure 2 shows all six Baltimore snapshots in the January hour containing the largest absolute Baltimore difference. Filled markers apply the same 0.5 m/s threshold as Table 2. The June speed comparison printed below Figure 1 in the manuscript uses results/averaging_order.csv (notebook section 4).

The saved heights are fixed above the local surface. The wind speeds vary from profile to profile. The hub levels give the speeds used for comparison. The lower levels extend below the first lidar gate. The remaining heights provide interpolation points for the rotor centers. These levels are a postprocessing choice and do not change the WRF vertical grid.

For Eq. (4) filter the June M1 table to gap_ms >= 0.5 and first_ms < 0. The first term compares the arithmetic disk mean with the hub. The second gives the extra speed from cubic averaging. For Figure 6, bias_C is WRF minus lidar for the 195 m minus 91 m contrast. An hour with large positive and negative snapshots enters both groups, but enters the combined mean once.
