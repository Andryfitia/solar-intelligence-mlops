from pydantic import BaseModel

class Site(BaseModel):
    id: str
    name: str
    latitude: float
    longitude: float
    region: str

class ForecastSummary(BaseModel):
    pv_kwh: float
    demand_kwh: float
    unmet_kwh: float
    curtailed_kwh: float
    direct_kwh: float
    discharge_output_kwh: float
    loss_kwh: float
    coverage_pct: float
    final_soc_pct: float
    minimum_soc_pct: float
    shortage_hours: int
    risk: str
    peak_solar_kw: float
    peak_demand_kw: float

class HourlyForecast(BaseModel):
    hour: int
    timestamp: str
    pv_kwh: float
    demand_kwh: float
    direct_kwh: float
    charge_input_kwh: float
    discharge_output_kwh: float
    curtailed_kwh: float
    unmet_kwh: float
    loss_kwh: float
    battery_kwh: float
    battery_pct: float
    soc_change_kwh: float
    temperature_c: float
    irradiance_wm2: float
    cloud_pct: float

class LoadShift(BaseModel):
    from_hour: int
    to_hour: int
    kwh: float


class StorageComparison(BaseModel):
    capacity_kwh: float
    initial_soc_pct: float
    avoided_kwh: float
    remaining_kwh: float


class Recommendation(BaseModel):
    level: str
    title: str
    detail: str
    shift: LoadShift | None = None
    storage: StorageComparison | None = None

class ForecastResponse(BaseModel):
    site: Site
    date: str
    model_version: str
    weather_source: str
    weather_warning: str | None
    target_provenance: str
    disclaimer: str
    summary: ForecastSummary
    hourly: list[HourlyForecast]
    recommendations: list[Recommendation]
