from datetime import date as Date, datetime, timedelta
from typing import Literal
from zoneinfo import ZoneInfo
from pydantic import BaseModel, ConfigDict, Field, field_validator
from src.inference.battery import MAX_CAPACITY_KWH

def tomorrow():
    return datetime.now(ZoneInfo("Indian/Antananarivo")).date()+timedelta(days=1)

class ForecastRequest(BaseModel):
    model_config=ConfigDict(extra="forbid",allow_inf_nan=False)
    site:Literal["antananarivo","fianarantsoa","mahajanga","toamasina","toliara"]="antananarivo"
    profile:Literal["household","school","business","community"]="household"
    date:Date=Field(default_factory=tomorrow)
    weather_mode:Literal["typical","live","clear","cloudy"]="typical"
    pv_kwp:float=Field(4,ge=0,le=500)
    battery_kwh:float=Field(8,ge=0,le=MAX_CAPACITY_KWH)
    daily_kwh:float=Field(8,ge=0.1,le=2000)
    initial_soc_pct:float=Field(55,ge=0,le=100)
    reserve_pct:float=Field(15,ge=0,le=100)
    efficiency:float=Field(.95,ge=.50,le=1)
    max_charge_kw:float=Field(5,ge=0,le=500)
    max_discharge_kw:float=Field(5,ge=0,le=500)

    @field_validator('date')
    @classmethod
    def supported_date(cls, value:Date):
        if not Date(2024,1,1) <= value <= Date(2100,12,31):
            raise ValueError('Choose a date between 2024 and 2100')
        return value
