"""Compare weather distributions; no claim of real-time monitoring."""
from __future__ import annotations

import numpy as np
import pandas as pd
from src.common import PROCESSED, DRIFT, write_json
from src.features.build import WEATHER

def psi(reference,current):
    edges=np.unique(np.quantile(reference,np.linspace(0,1,11)))
    if len(edges)<3:
        edges=np.unique(np.linspace(min(reference.min(),current.min()),max(reference.max(),current.max())+1e-8,6))
    if len(edges)<2:
        return 0.0
    edges[0],edges[-1]=-np.inf,np.inf
    a=np.histogram(reference,bins=edges)[0]/len(reference)
    b=np.histogram(current,bins=edges)[0]/len(current)
    a=np.maximum(a,1e-6); b=np.maximum(b,1e-6)
    return float(np.sum((b-a)*np.log(b/a)))

def main():
    df=pd.read_parquet(PROCESSED/"solar.parquet")
    reference=df[df.split=="train"]
    current=df[df.split=="test"]
    results=[]
    for column in WEATHER:
        value=psi(reference[column].to_numpy(),current[column].to_numpy())
        results.append({"feature":column,"psi":round(value,5),"status":"high" if value>=0.25 else "watch" if value>=0.1 else "stable",
                        "reference_mean":float(reference[column].mean()),"comparison_mean":float(current[column].mean())})
    report={"method":"Population Stability Index (decile bins)","reference":"Training weather","comparison":"Held-out test weather (seasonal backtest)",
            "reference_rows":len(reference),"comparison_rows":len(current),"features":results,
            "drifted_features":sum(r["status"]=="high" for r in results),
            "note":"Thresholds 0.10 and 0.25 are heuristic. Seasonal change is expected; inspect drift before deciding on retraining."}
    write_json(DRIFT,report)
    print(report)

if __name__ == "__main__":
    main()
