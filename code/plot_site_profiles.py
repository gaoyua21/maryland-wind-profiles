"""Figure 1. Mean wind profiles from the three sites."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import wind_tools as wt

root = Path(__file__).resolve().parents[1]
tables = root / "results" / "tables"
figures = root / "results" / "figures"
figures.mkdir(parents=True, exist_ok=True)
tables.mkdir(parents=True, exist_ok=True)
geometry = pd.read_csv(root/"data"/"turbine_types.csv")
style = {"AMF1":("Baltimore M1","tab:green","o","-"),
         "S3":("Kent Island S3","firebrick","s","--"),
         "Offshore":("Offshore point","dodgerblue","^","-.")}
cases = ["20250124","20250626"]
means = []
for ev in cases:
    d = pd.read_csv(root/"data"/f"site_profiles_{ev}.csv",parse_dates=["time"])
    wspd = d.pivot(index=["time","height_m"],columns="site",values="wind_speed_ms")
    common = wspd.dropna().groupby(level="height_m").mean()
    means.append(common)
pd.concat(means, keys=cases, names=["event","height_m"]).to_csv(tables/"site_profiles_summary.csv")
with plt.rc_context({"font.size":11,"axes.titlesize":12,"pdf.fonttype":42,
                     "axes.spines.top":False,"axes.spines.right":False,
                     "axes.edgecolor":"#6b7277","axes.linewidth":.8}):
    fig,axes = plt.subplots(1,2,figsize=(9.3,5.45),sharex=True,sharey=True)
    fig.subplots_adjust(left=.085,right=.984,bottom=.195,top=.91,wspace=.12)
    for ax,p,letter,ev in zip(axes,means,"ab",cases):
        start,stop = wt.window(ev)
        title = f"({letter})  {start:%d}–{stop-pd.Timedelta(days=1):%d %B %Y} UTC"
        ax.set_title(title,loc="left",pad=9)
        ax.set_axisbelow(True)
        ax.grid(color="#e1e4e6",lw=.7)
        for height in geometry.hub_m:
            ax.axhline(height,color="#686f73",lw=.9,ls="--",zorder=1.5)
        for name,(label,color,marker,ls) in style.items():
            ax.plot(p[name],p.index,marker=marker,color=color,ls=ls,lw=1.65,
                    ms=4.3,markerfacecolor="white" if name=="S3" else color,
                    markeredgewidth=1.0,label=label)
        ax.set_xlabel("Mean WRF wind speed (m s$^{-1}$)")
    axes[0].set_ylabel("Height above ground (m)")
    axes[0].set_ylim(0,500)
    xmin = np.floor(min(p.min().min() for p in means) - .1)
    xmax = np.ceil(max(p.max().max() for p in means) + .1)
    axes[0].set_xlim(xmin,xmax)
    handles = axes[0].get_legend_handles_labels()[0]
    hubs = " and ".join(f"{h:g}" for h in geometry.hub_m)
    handles.append(Line2D([],[],ls="--",lw=.9,color="#686f73",label=f"Hub heights ({hubs} m)"))
    fig.legend(handles=handles,loc="lower center",ncol=len(handles),frameon=False,
               fontsize=10.5,handlelength=2.8,columnspacing=1.8,bbox_to_anchor=(.535,.003))
    for ext in ["png","pdf"]:
        fig.savefig(figures/f"Maryland_three_site_profiles.{ext}",dpi=360)
    plt.close(fig)
