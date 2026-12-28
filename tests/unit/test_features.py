import numpy as np
import pandas as pd
from src.features.build import features, physical_pv
from monitoring.drift import psi

def test_pv_at_night():
    frame=pd.DataFrame({"timestamp":["2025-01-01T00:00","2025-01-01T12:00"],"shortwave_radiation":[0,800],"temperature_2m":[22,28],"wind_speed_10m":[1,1]})
    f=features(frame)
    assert physical_pv(f)[0]==0
    assert 0<physical_pv(f)[1]<1.25
    assert f.hour.tolist()==[0,12]

def test_psi_identical_and_shifted():
    a=np.linspace(0,1,1000)
    assert psi(a,a)==0
    assert psi(a,a+5)>.25
