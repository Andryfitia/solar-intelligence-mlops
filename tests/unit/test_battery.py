import pytest
from src.inference.battery import dispatch

def simulate(pv,load,**kwargs):
    return dispatch(pv,load,**({"capacity":8,"initial_soc_pct":50,"reserve_pct":10,"efficiency":.95,"max_charge_kw":3,"max_discharge_kw":3}|kwargs))

def test_energy_balance_and_soc_bounds():
    rows=simulate([0,5,0,9],[2,1,5,0])
    for r in rows:
        assert 0<=r["battery_kwh"]<=8
        assert r["pv_kwh"]+r["discharge_output_kwh"]+r["unmet_kwh"]==pytest.approx(r["demand_kwh"]+r["charge_input_kwh"]+r["curtailed_kwh"])
        assert r["soc_change_kwh"]==pytest.approx(r["charge_input_kwh"]-r["discharge_output_kwh"]-r["loss_kwh"])

def test_zero_storage():
    rows=simulate([0,5],[2,1],capacity=0)
    assert rows[0]["unmet_kwh"]==2
    assert rows[1]["curtailed_kwh"]==4

def test_reserve_and_discharge_limit():
    row=simulate([0],[12],reserve_pct=25,max_discharge_kw=1)[0]
    assert row["discharge_output_kwh"]<=1
    assert row["battery_pct"]>=25
