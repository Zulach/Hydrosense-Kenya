import pytest
import pandas as pd
import numpy as np
from src.data_cleaning import (
    load_and_clean_weather, load_and_clean_soil_data, 
    detect_outliers_iqr, detect_outliers_zscore
)
import os

def test_weather_cleaning(sample_weather_data, tmp_path):
    # Create a temporary raw file with an outlier
    raw_path = tmp_path / "raw_weather.csv"
    sample_weather_data.loc[0, 'temperature_c'] = 45.0 # Outlier (>38)
    sample_weather_data.loc[1, 'rainfall_mm'] = np.nan # Missing
    sample_weather_data.to_csv(raw_path, index=False)
    
    df_cleaned = load_and_clean_weather(raw_path)
    
    # Check outlier was handled (interpolated)
    assert df_cleaned.loc[0, 'temperature_c'] < 45.0
    # Check missing was interpolated
    assert not np.isnan(df_cleaned.loc[1, 'rainfall_mm'])
    # Check rainfall clipped to non-negative
    assert (df_cleaned['rainfall_mm'] >= 0).all()

def test_soil_cleaning(sample_soil_data, tmp_path):
    raw_path = tmp_path / "raw_soil.csv"
    # Create 3 rows: Zone_A, Zone_B (valid), Zone_B (fault)
    csv_content = """timestamp,zone_id,soil_moisture_pct,tank_level_liters,pump_flow_lpm,pump_power_watts,sensor_status
2026-03-01 12:00,Zone_A,33.2,4829,18.8,437,OK
2026-03-01 12:00,Zone_B,34.7,4728,22.1,461,OK
2026-03-02 12:00,Zone_B,8.5,4728,22.1,461,OK
"""
    with open(raw_path, 'w') as f:
        f.write(csv_content)
    
    df_cleaned = load_and_clean_soil_data(raw_path)
    
    # Check moisture fault was handled for the second row of Zone_B
    # Index 1 and 2 are Zone_B. Row with index 2 had 8.5%.
    assert df_cleaned.loc[2, 'soil_moisture_pct'] == 34.7
    # Check moisture was filled from the previous valid row
    assert df_cleaned.loc[2, 'soil_moisture_pct'] > 15.0

def test_iqr_outliers():
    data = pd.Series([10, 12, 11, 13, 100, 11, 12]) # 100 is outlier
    outliers = detect_outliers_iqr(data)
    assert 100 in outliers.values
    assert 10 not in outliers.values

def test_zscore_outliers():
    data = pd.Series([1, 1.1, 0.9, 1.2, 10.0, 1.0, 1.1]) # 10 is outlier
    outliers = detect_outliers_zscore(data, threshold=2.0)
    assert 10.0 in outliers.values
