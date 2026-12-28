from __future__ import annotations

import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from src.common import ROOT, METRICS

def main():
    stats=json.loads(METRICS.read_text(encoding="utf-8"))
    out=ROOT/"reports/figures"
    out.mkdir(parents=True,exist_ok=True)
    fig,axes=plt.subplots(2,1,figsize=(12,6),layout="constrained")
    fig.suptitle("HELIO / Chronological held-out evaluation (simulated targets)",fontweight="bold",fontsize=15)
    for ax,task,label in zip(axes,["solar","demand"],["Solar kWh / kWp / hour","Demand share of daily energy"]):
        sample=pd.read_csv(ROOT/f"reports/metrics/{task}-holdout.csv")
        ax.plot(sample.actual,label="Simulated target",color="#8397a3",linewidth=1.3)
        ax.plot(sample.predicted,label=stats[task]["selected"],color="#0d8768",linewidth=1.4)
        ax.set_ylabel(label); ax.grid(alpha=.18); ax.legend(loc="upper right",frameon=False)
        ax.set_xlabel("Held-out hour (Antananarivo)")
        ax.spines[["top","right"]].set_visible(False)
    fig.savefig(out/"evaluation.png",dpi=160,bbox_inches="tight")
    plt.close(fig)

if __name__ == "__main__":
    main()
