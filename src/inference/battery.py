"""One-hour energy balance for an isolated solar + battery system."""
from __future__ import annotations

def dispatch(pv, load, *, capacity, initial_soc_pct, reserve_pct, efficiency, max_charge_kw, max_discharge_kw):
    soc = capacity*initial_soc_pct/100
    reserve = capacity*reserve_pct/100
    rows=[]
    for production, demand in zip(pv, load, strict=True):
        production=max(0,float(production)); demand=max(0,float(demand))
        direct=min(production,demand)
        surplus=production-direct
        deficit=demand-direct
        charge=min(surplus,max_charge_kw,max(0,(capacity-soc)/efficiency))
        discharge=min(deficit,max_discharge_kw,max(0,soc-reserve)*efficiency)
        previous=soc
        soc=max(0,min(capacity,soc+charge*efficiency-discharge/efficiency))
        if abs(soc) < 1e-10:
            soc=0.0
        unmet=max(0,deficit-discharge)
        # Suppress only floating-point residue, consistently for all consumers.
        if unmet < 1e-9:
            unmet = 0.0
        curtailed=max(0,surplus-charge)
        loss=charge*(1-efficiency)+discharge*(1/efficiency-1)
        rows.append({"pv_kwh":production,"demand_kwh":demand,"direct_kwh":direct,
                     "charge_input_kwh":charge,"discharge_output_kwh":discharge,
                     "curtailed_kwh":curtailed,"unmet_kwh":unmet,"loss_kwh":loss,
                     "battery_kwh":soc,"battery_pct":soc/capacity*100 if capacity else 0,
                     "soc_change_kwh":soc-previous})
    return rows
