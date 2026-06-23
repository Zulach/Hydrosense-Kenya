import pytest
import pandas as pd
import numpy as np
from io import StringIO

@pytest.fixture
def sample_weather_data():
    csv_content = """date,rainfall_mm,temperature_c,humidity_pct,wind_speed_mps,solar_index
2026-03-01,3.2,23.8,69.7,2.28,0.78
2026-03-02,2.2,25.9,62.0,1.62,0.71
2026-03-03,3.0,26.8,64.4,2.11,0.75
"""
    return pd.read_csv(StringIO(csv_content))

@pytest.fixture
def sample_crop_params():
    return {
        'zone_id': 'Zone_A',
        'crop_type': 'tomato',
        'area_m2': 120,
        'min_moisture_pct': 22.0,
        'target_moisture_pct': 33.0,
        'field_capacity_pct': 41.0,
        'drainage_coefficient': 0.18
    }

@pytest.fixture
def sample_soil_data():
    csv_content = """timestamp,zone_id,soil_moisture_pct,tank_level_liters,pump_flow_lpm,pump_power_watts,sensor_status
2026-03-01 12:00,Zone_A,33.2,4829,18.8,437,OK
2026-03-01 12:00,Zone_B,34.7,4728,22.1,461,OK
"""
    return pd.read_csv(StringIO(csv_content))
