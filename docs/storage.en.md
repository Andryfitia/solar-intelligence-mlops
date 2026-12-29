# Would a larger battery help?

For a household in Antananarivo on 1 October 2025, choose typical weather, 4 kWp, 8 kWh of demand and a 1 kWh battery. Keep the other defaults. Select **Compare battery capacity → Try this capacity** and rerun the scenario. The 3.6 kWh alternative cuts unmet demand from **3.074 to 1.040 kWh**. It cannot supply the remaining early deficit using sunlight that arrives later.

The [capacity search](../src/inference/battery.py) keeps the original hourly demand, production, charge and discharge limits, efficiency and reserve percentage. Increasing capacity at a fixed initial charge percentage would introduce extra usable energy. Instead, the comparison holds the initial difference from reserve in kWh constant. In this example, 55% charge minus 15% reserve on a 1 kWh battery leaves 0.4 kWh above reserve. With 3.6 kWh, the starting charge becomes 15% + 100 × 0.4 / 3.6 ≈ 26.11%.

With these constraints, more storage cannot increase unmet demand. Binary search finds the smallest larger capacity in 0.1 kWh steps that matches the minimum shortfall at the API ceiling of 1,000 kWh within 10⁻⁸ kWh. Helio shows a comparison only for improvements of about 1 Wh or more. The API returns the exact starting charge, capacity, avoided deficit and remaining deficit in `recommendations[].storage`. Use the unrounded values for replay. A live run may fetch different weather.

## Experiment on 1 October 2025

Each row sums 20 simulations across five cities and four [profiles](../configs/project.json). Each simulation uses either no battery or the profile's default capacity. The last column substitutes the proposed capacity where one helps. Load shifting is excluded.

| Weather | Starting storage | Improved cases | Unmet before (kWh) | Unmet after (kWh) |
| --- | --- | ---: | ---: | ---: |
| Cloudy | None | 18/20 | 164.078 | 119.220 |
| Typical | None | 20/20 | 117.679 | 46.469 |
| Clear | None | 20/20 | 112.402 | 44.360 |
| Cloudy | Profile default | 0/20 | 14.230 | 14.230 |
| Typical | Profile default | 0/20 | 0 | 0 |
| Clear | Profile default | 0/20 | 0 | 0 |

Run `python -m scripts.compare_storage` to [reproduce the comparison](../scripts/compare_storage.py), verify each proposed alternative and time the search. The [tests](../tests/unit/test_storage.py) compare binary search against an exhaustive grid on controlled inputs. These scenarios cover one simulated day. Annual reliability, cost and field accuracy remain unknown.
