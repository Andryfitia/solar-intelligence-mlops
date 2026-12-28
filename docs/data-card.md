# HELIO data card

## Origin and scope

The committed archive is real historical **meteorological reanalysis** (ERA5 via Open-Meteo), not observed electrical production or consumption. Five city-center coordinates in Madagascar cover a range of climates. The two-year period contains 24 hourly rows per site/day. Source URLs, variables, units, retrieval timestamp, attribution and SHA-256 are machine-readable in data/raw/weather-source.json.

Original weather provider: https://open-meteo.com/en/docs/historical-weather-api (CC BY 4.0 data license).
ERA5 source: ECMWF / Copernicus Climate Change Service.

## Features / labels

- Shortwave radiation in W/m² is the preceding-hour mean as defined by the provider.
- Temperature in degrees Celsius; cloud cover percent; wind in meters per second.
- Local timestamps are Indian/Antananarivo. Hours are model interval labels.
- The PV target is generated as hourly modeled kWh per kWp from irradiance, a performance factor of 0.82, a cell-temperature derating formula and seeded noise. It is clipped to zero in darkness.
- Demand labels are synthetic positive time-of-day weights per use case with weekend, temperature (community profile) and seeded random effects, normalized per site/date. The API scales hourly shares to user-provided daily kWh.
- Only weather and calendar features are exposed to the model. No target-derived features are used.
- Typical weather is a monthly/hourly mean of the training period only. Clear/cloudy scenarios modify typical irradiance and cloud cover. Live API forecast is optional.

## Limitations

This is a reproducible academic simulation; synthetic energy labels cannot establish accuracy for real-world energy forecasts. Weather reanalysis is a gridded estimate, not a station observation. The model makes no claims of reliable capacity sizing, financial savings or equipment control. Daily demand is an explicit scenario input. Actual deployment requires metered PV and load, quality review, in-field and site-specific calibration, and a qualified energy professional.
