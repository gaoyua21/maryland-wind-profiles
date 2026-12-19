"""Plot the June counts calculated from the three-site ten-minute export.

Run with Python 3 and Matplotlib. The source table contains counts over five
UTC days. Each local clock hour contains 30 ten-minute model outputs per site.
"""
import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch

root = Path(__file__).resolve().parents[1]
tables = root / "results" / "tables"
figures = root / "results" / "figures"
figures.mkdir(parents=True, exist_ok=True)
with (tables / "june_hour_counts.csv").open(encoding="utf-8", newline="") as f:
    data = list(csv.DictReader(f))
hours = [int(row["hour_EDT"]) for row in data]
sites = [
    ("AMF1", "(a)  Baltimore M1", "tab:green"),
    ("S3", "(b)  Kent Island S3", "firebrick"),
    ("Offshore", "(c)  Offshore point", "dodgerblue"),
]
plt.rcParams.update({
    "font.size": 9, "font.family": "DejaVu Sans",
    "axes.linewidth": .7, "axes.edgecolor": "#555555",
    "xtick.labelsize": 8, "ytick.labelsize": 8,
    "axes.spines.top": False, "axes.spines.right": False,
    "pdf.fonttype": 42, "hatch.linewidth": .85,
})
fig, axes = plt.subplots(3, 1, figsize=(6.48, 4.45), sharex=True)
fig.subplots_adjust(left=.102, right=.987, bottom=.116, top=.838, hspace=.52)
for ax, (site, title, color) in zip(axes, sites):
    positive = [int(row[site + "_rotor_faster"]) for row in data]
    negative = [int(row[site + "_hub_faster"]) for row in data]
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#d8d8d8", linewidth=.5)
    ax.bar(hours, positive, width=.79, color=color, edgecolor=color, linewidth=[.7 if n else 0 for n in positive])
    ax.bar(hours, negative, width=.79, bottom=positive, facecolor="white",
           edgecolor=color, hatch="////", linewidth=[.85 if n else 0 for n in negative])
    ax.set_title(title, loc="left", fontsize=9.5, pad=3)
    ax.set_ylim(0, 30.6)
    ax.set_yticks([0, 10, 20, 30])
    ax.set_xlim(-.55, 23.55)
    ax.tick_params(direction="out", length=2.5, width=.65)
# Show how the two signs add up to 30 profiles at 01 AM EDT.
a = int(data[1]["AMF1_rotor_faster"])
b = int(data[1]["AMF1_hub_faster"])
axes[0].annotate(f"01 AM EDT    {a} + {b} = {a+b} profiles", xy=(1.48, 27), xytext=(5.0,26.8),
                 fontsize=8.2, color="#263d32", ha="left", va="center",
                 arrowprops=dict(arrowstyle="->", color="#36483f", lw=.7))
axes[0].set_title("June 2025 heat wave", loc="right", fontsize=8.5, pad=3)
axes[-1].set_xticks(hours, [f"{hr % 12 or 12}\n{'AM' if hr < 12 else 'PM'}" for hr in hours])
axes[-1].set_xlabel("Local hour (EDT, UTC−4)", labelpad=5)
fig.text(.023, .485, "Profiles meeting the threshold (out of 30)", va="center",
         ha="center", rotation=90, fontsize=9)
legend = [
    Patch(facecolor="#555555", edgecolor="#555555",
          label=r"$\Delta U \geq 0.5$ m s$^{-1}$"),
    Patch(facecolor="white", edgecolor="#555555", hatch="////",
          label=r"$\Delta U \leq -0.5$ m s$^{-1}$"),
]
fig.legend(handles=legend, loc="upper center", ncol=2, bbox_to_anchor=(.514, .997),
           fontsize=8.7, frameon=False, handlelength=1.7, columnspacing=1.7)
for extension in ["pdf", "png"]:
    fig.savefig(figures / f"june_hour.{extension}", dpi=400, facecolor="white",
                bbox_inches="tight", pad_inches=.045)
plt.close(fig)
