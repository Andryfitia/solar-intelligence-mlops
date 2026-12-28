"""Optional interactive Evidently data-drift report from the frozen backtest."""
from __future__ import annotations

import pandas as pd
from evidently import Report
from evidently.presets import DataDriftPreset
from src.common import ROOT, PROCESSED
from src.features.build import WEATHER

def main():
    df=pd.read_parquet(PROCESSED/"solar.parquet")
    reference=df.loc[df.split=="train",WEATHER]
    current=df.loc[df.split=="test",WEATHER]
    reference=reference.sample(n=min(len(reference),10000),random_state=42)
    snapshot=Report([DataDriftPreset()]).run(current_data=current,reference_data=reference)
    out=ROOT/"reports/evidently.html"
    snapshot.save_html(str(out))
    print("Evidently report:",out)

if __name__=="__main__":
    main()
