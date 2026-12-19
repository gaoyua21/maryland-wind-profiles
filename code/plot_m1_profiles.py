"""Figure 6. Compare WRF and lidar means within two sets of M1 hours.

Run lidar_hourly.py first. Hours come from the modeled ten-minute differences.
One hour belongs to both sets. Average equally over hours at each height.
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
tables = root / "results" / "tables"
figures = root / "results" / "figures"
figures.mkdir(parents=True, exist_ok=True)
selected = pd.read_csv(tables / 'm1_selected_hours.csv', parse_dates=['hour_utc'])
from lidar_hourly import profile_pairs
pairs = profile_pairs(root / 'data').rename(columns={"hour_utc":"time"})
m1 = pairs.loc[(pairs.station == 'M1') & pairs.paired]
profile = []
for group in ['positive', 'negative']:
    hours = selected.loc[selected[group] > 0, 'hour_utc']
    sub = m1[m1.time.isin(hours)]
    p = sub.groupby('height').agg(wrf_ms=('nwf','mean'), lidar_ms=('lidar','mean'),
                                  hours=('time','nunique')).reset_index()
    p['group'] = group
    profile.append(p)
pd.concat(profile).to_csv(tables / 'm1_mean_profiles.csv', index=False,
                          float_format='%.6f')
plt.rcParams.update({'font.size':9, 'font.family':'DejaVu Sans', 'axes.linewidth':.7,
     'axes.edgecolor':'#494949','axes.spines.top':False,'axes.spines.right':False,
     'xtick.labelsize':8.3, 'ytick.labelsize':8.3, 'pdf.fonttype':42})
fig, axes = plt.subplots(1, 2, figsize=(6.5, 3.78), sharex=True, sharey=True)
fig.subplots_adjust(left=.111, right=.987, top=.796, bottom=.144, wspace=.107)
for ax, p, letter, symbol in zip(axes, profile, 'ab', ['≥ 0.5','≤ −0.5']):
    ax.set_axisbelow(True)
    observed = ax.axhspan(p.height.min(), 200, facecolor='#e4eded', zorder=0,
                          label='Rotor from lowest gate to tip (91–200 m)')
    ax.grid(axis='x', color='#dbdfe0', lw=.45)
    tip = ax.axhline(200, color='#717a80', lw=.8, zorder=1, label='Upper blade tip (200 m)')
    hub = ax.axhline(119, color='#536368', linestyle=(0,(1,2)), lw=1, zorder=1,
                     label='Hub height (119 m)')
    wrf, = ax.plot(p.wrf_ms, p.height, color='#087657', marker='o', ms=3.2,lw=1.4,label='WRF')
    lidar, = ax.plot(p.lidar_ms,p.height,color='#203648',linestyle=(0,(4,2)),marker='s',
                     mfc='white',ms=3.2,mew=.87,lw=1.23,label='Lidar')
    ax.set(xlim=(3.5,10.6),ylim=(75,496), xticks=[4,5,6,7,8,9,10],
           yticks=[91,119,143,200,300,400,481])
    ax.tick_params(length=2.3,pad=3)
    ax.set_title(f"({letter})  WRF ΔU {symbol} m s$^{{-1}}$  ({p.hours.iloc[0]} hours)",
                 loc='left', fontsize=9.3, pad=6)
axes[0].set_ylabel('Height above ground (m)',labelpad=4)
fig.text(.55,.016,'Mean wind speed (m s$^{-1}$)',ha='center',va='bottom',fontsize=9.2)
for handles, y in [([wrf, lidar, observed], .989), ([hub, tip], .932)]:
    fig.legend(handles=handles, loc='upper center', bbox_to_anchor=(.54,y),
               borderaxespad=0, borderpad=0, frameon=False, ncol=len(handles),
               handlelength=2.5, columnspacing=2.2, fontsize=8.9)
for ext in ['pdf','png']:
    fig.savefig(figures / f'm1_profile_groups.{ext}', dpi=400,
                bbox_inches='tight', pad_inches=.045)
plt.close(fig)
