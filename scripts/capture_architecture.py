"""Render the implemented pipeline architecture as a deliverable PNG/SVG."""
from __future__ import annotations
from pathlib import Path
import os
import argparse
os.environ.setdefault('MPLCONFIGDIR',str(Path(__file__).resolve().parents[1]/'.cache/matplotlib'))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT=Path(__file__).resolve().parents[1]
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--free',action='store_true',help='Render the Render + Hugging Face Static deployment variant')
    free=parser.parse_args().free
    fig,ax=plt.subplots(figsize=(15,8.6),dpi=160)
    fig.patch.set_facecolor("#f3f6f3"); ax.set_facecolor("#f3f6f3")
    ax.set_xlim(0,15);ax.set_ylim(0,8.6);ax.axis("off")
    ax.text(.55,8.10,"HELIO.",fontsize=31,fontweight="bold",color="#1a352a",va="center")
    ax.text(.55,7.67,"End-to-end solar intelligence MLOps architecture",fontsize=16,color="#53695d",va="center")
    ax.text(14.45,8.03,"MADAGASCAR  /  ACADEMIC PILOT",fontsize=10,fontweight="bold",color="#567366",ha="right")
    def node(x,y,w,h,title,subtitle,fc="#ffffff",ec="#d3e2d7"):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.025,rounding_size=.13",lw=1.2,fc=fc,ec=ec))
        ax.text(x+.17,y+h-.26,title,fontsize=11.5,fontweight="bold",color="#1a352a",va="top")
        ax.text(x+.17,y+h-.64,subtitle,fontsize=9,color="#586e62",linespacing=1.45,va="top")
    def arrow(x1,y1,x2,y2,style="-",color="#537b65"):
        ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle="-|>",mutation_scale=13,lw=1.3,linestyle=style,color=color,shrinkA=0,shrinkB=0))
    ax.text(.55,7.04,"DATA & TRAINING  /  DVC DAG",fontsize=10,fontweight="bold",color="#24744b")
    node(.55,5.65,2.55,1.18,"01  Weather data","Open-Meteo / ERA5\n5 cities, 2024-2025")
    node(3.42,5.65,2.55,1.18,"02  Validate","Schema, continuity, ranges\nSHA-256 verification")
    node(6.29,5.65,2.55,1.18,"03  Features","Temporal + weather inputs\nSimulated energy labels")
    node(9.16,5.65,2.55,1.18,"04  Train & select","Histogram boosting + Ridge\nChronological validation")
    node(12.03,5.65,2.42,1.18,"05  Evaluate","Held-out test + baseline\nMAE, RMSE, R-squared")
    for x in [3.10,5.97,8.84,11.71]:arrow(x,6.24,x+.32,6.24)
    node(6.29,3.94,2.55,1.08,"Monitor weather","PSI drift, held-out window\nReview before retraining",fc="#e8f2e9")
    node(9.16,3.94,2.55,1.08,"MLflow tracking","Parameters, metrics, runs\nModel & report artifacts",fc="#e8f2e9")
    node(12.03,3.94,2.42,1.08,"Versioned bundle","Trusted joblib model\nDVC lock + evaluation",fc="#e8f2e9")
    arrow(7.565,5.65,7.565,5.02);arrow(10.435,5.65,10.435,5.02);arrow(13.24,5.65,13.24,5.02)
    ax.text(.55,3.33,("SERVING & DEPLOYMENT / FREE HOSTING" if free else "SERVING & DEPLOYMENT"),fontsize=10,fontweight="bold",color="#24744b")
    node(.55,1.76,3.14,1.34,"06  FastAPI inference","POST /api/v1/forecast\nML hourly PV + demand profile\nLive weather or climatology")
    node(4.02,1.76,3.14,1.34,"07  Energy simulation","PV-to-load, battery SOC\nLimits, losses, unserved energy\nRules-based recommendations")
    node(7.49,1.76,3.14,1.34,"08  HELIO dashboard","React / TypeScript / Vite\n24h charts, scenarios, metrics\nCSV export + API reference")
    node(10.96,1.76,3.49,1.34,("09  Render + Hugging Face" if free else "09  Docker + Hugging Face"),("Docker API on Render\nReact on HF Static Spaces\nGitHub Actions build & test" if free else "Single container on port 7860\nPublic dashboard and REST API\nGitHub Actions build & test"),fc="#e8f2e9")
    for x in [3.69,7.16,10.63]:arrow(x,2.43,x+.33,2.43)
    ax.plot([13.24,13.24,3.40],[3.94,3.55,3.55],color="#537b65",lw=1.25)
    arrow(3.40,3.55,3.40,3.10)
    ax.add_patch(FancyBboxPatch((.55,.63),13.90,.65,boxstyle="round,pad=.02,rounding_size=.10",fc="#dfeae0",ec="#dfeae0"))
    ax.text(.75,.96,"GIT + DVC  /  REPRODUCIBILITY     -     PYTEST  /  AUTOMATED CHECKS     -     GITHUB ACTIONS  /  CONTINUOUS INTEGRATION",fontsize=10,fontweight="bold",color="#305b43",va="center")
    ax.text(.55,.20,"Weather is historical ERA5 reanalysis. Electricity targets are simulated; predictions support scenario planning, not equipment control.",fontsize=9,color="#53695d")
    out=ROOT/"docs/architecture";out.mkdir(parents=True,exist_ok=True)
    fig.savefig(out/("helio-pipeline-free.png" if free else "helio-pipeline.png"),dpi=160,bbox_inches="tight",facecolor=fig.get_facecolor(),pad_inches=.15)
    fig.savefig(out/("helio-pipeline-free.svg" if free else "helio-pipeline.svg"),bbox_inches="tight",facecolor=fig.get_facecolor(),pad_inches=.15)
    plt.close(fig)
    print("Architecture PNG and SVG saved to docs/architecture")

if __name__=="__main__":
    main()
