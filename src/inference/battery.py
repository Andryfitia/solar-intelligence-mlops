"""One-hour energy balance for an isolated solar + battery system."""
from __future__ import annotations

MAX_CAPACITY_KWH = 1000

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


def storage_comparison(rows, args):
    """Smallest larger 0.1 kWh size attaining the best daily unmet energy.

    Keep initial energy relative to the reserve constant. Otherwise an oversized
    battery could appear to help just by starting with more energy.
    """
    capacity = args["battery_kwh"]
    baseline = sum(row["unmet_kwh"] for row in rows)
    if (capacity >= MAX_CAPACITY_KWH or baseline < 0.001 or args["reserve_pct"] == 100
            or not any(row["curtailed_kwh"] > 0 for row in rows)):
        return None

    pv = [row["pv_kwh"] for row in rows]
    load = [row["demand_kwh"] for row in rows]
    reserve = args["reserve_pct"]
    offset = (args["initial_soc_pct"] - reserve) * capacity

    def simulate(tenths):
        size = tenths / 10
        initial = reserve + offset / size
        trial = dispatch(pv, load, capacity=size, initial_soc_pct=initial, reserve_pct=reserve,
                         efficiency=args["efficiency"], max_charge_kw=args["max_charge_kw"],
                         max_discharge_kw=args["max_discharge_kw"])
        return sum(row["unmet_kwh"] for row in trial)

    # More headroom can only increase stored energy above reserve at each step.
    # Find the first size on the minimum-shortfall plateau by binary search.
    low, high = int(capacity * 10) + 1, MAX_CAPACITY_KWH * 10
    best = simulate(high)
    if baseline - best < 0.001:
        return None
    while low < high:
        mid = (low + high) // 2
        if simulate(mid) <= best + 1e-8:
            high = mid
        else:
            low = mid + 1
    size = low / 10
    remaining = simulate(low)
    return {"capacity_kwh": size, "initial_soc_pct": reserve + offset / size,
            "avoided_kwh": baseline - remaining, "remaining_kwh": remaining}
