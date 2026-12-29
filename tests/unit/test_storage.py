"""Independent checks of the battery capacity search."""
import pytest

from src.inference.battery import dispatch, storage_comparison


def simulate(pv, load, **options):
    args = dict(battery_kwh=0, reserve_pct=0, initial_soc_pct=0, efficiency=1,
                max_charge_kw=5, max_discharge_kw=5) | options
    params = args.copy()
    rows = dispatch(pv, load, capacity=params.pop("battery_kwh"), **params)
    return storage_comparison(rows, args)


@pytest.mark.parametrize("pv,load,options", [
    ([0, 3], [1, 0], {}),  # Tomorrow's energy cannot cover an earlier deficit.
    ([0, 0], [0, 2], dict(battery_kwh=1, initial_soc_pct=100)),
    ([3, 0], [0, 2], dict(battery_kwh=1, max_charge_kw=1)),
    ([3, 0], [0, 2], dict(battery_kwh=1, max_discharge_kw=1)),
    ([3, 0], [0, 2], dict(reserve_pct=100)),
    ([3, 0], [0, 0.0005], {}),
    ([3, 0], [0, 2], dict(battery_kwh=1000, initial_soc_pct=100, max_discharge_kw=1)),
])
def test_skip_unhelpful_comparisons(pv, load, options):
    assert simulate(pv, load, **options) is None


def test_storage_only_helps_after_charge():
    candidate = simulate([0, 3, 0], [1, 0, 2], reserve_pct=20)
    assert candidate == pytest.approx(dict(capacity_kwh=2.5, initial_soc_pct=20,
                                           avoided_kwh=2, remaining_kwh=1))


def test_round_trip_losses_and_smallest_grid_step():
    candidate = simulate([2, 0], [0, 2], efficiency=0.8)
    assert candidate["capacity_kwh"] == 1.6
    assert candidate["avoided_kwh"] == pytest.approx(2 * 0.8**2)


@pytest.mark.parametrize("initial", [5, 25, 80, 100])
def test_match_exhaustive_grid_with_fixed_initial_energy(initial):
    pv = [0, 4, 0, 2, 0]
    load = [0.5, 0, 2, 0, 3]
    options = dict(reserve_pct=25, efficiency=0.93, max_charge_kw=3, max_discharge_kw=2.5)
    candidate = simulate(pv, load, battery_kwh=1, initial_soc_pct=initial, **options)
    deficits = {}
    for step in range(11, 101):
        capacity = step / 10
        start = 25 + (initial - 25) / capacity
        trial = dispatch(pv, load, capacity=capacity, initial_soc_pct=start, **options)
        deficits[capacity] = sum(row["unmet_kwh"] for row in trial)
    best = min(deficits.values())
    assert candidate["capacity_kwh"] == min(k for k, v in deficits.items() if v <= best + 1e-8)
    assert candidate["remaining_kwh"] == pytest.approx(best)
    assert (candidate["initial_soc_pct"] - 25) * candidate["capacity_kwh"] == pytest.approx(initial - 25)
