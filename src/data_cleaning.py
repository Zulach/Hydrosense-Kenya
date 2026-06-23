"""
data_cleaning.py — Data Cleaning and Quality Control for HydroSense-Kenya

Handles loading, cleaning, and validation of weather, soil sensor, and
crop parameter datasets. Documents all cleaning decisions for scientific
reproducibility.

Reference: ICS 2207 Capstone Project Specification, Level 4.
"""

import pandas as pd
import numpy as np


# ============================================================================
# Dataset Loading and Cleaning
# ============================================================================

def load_and_clean_weather(filepath):
    """
    Load and clean the weather dataset.

    Cleaning steps:
    1. Flag impossible temperatures (>38°C for Kenya) → replace with NaN.
    2. Flag extreme rainfall outliers (>80mm in a day) → keep as plausible
       extreme event per spec (85mm on Mar 26 documented).
    3. Interpolate missing temperature, humidity, and rainfall values.
    4. Ensure solar_index is in [0, 1] range.

    Args:
        filepath: Path to weather_daily.csv.

    Returns:
        pd.DataFrame: Cleaned weather data.
    """
    df = pd.read_csv(filepath, na_values=["NA", "", "nan"])

    # Parse dates
    df['date'] = pd.to_datetime(df['date'])

    # 1. Flag impossible temperature values (Kenya max ~38°C)
    KENYA_MAX_TEMP = 38.0
    temp_outliers = df['temperature_c'] > KENYA_MAX_TEMP
    df.loc[temp_outliers, 'temperature_c'] = np.nan

    # 2. Interpolate missing values with linear method
    for col in ['temperature_c', 'humidity_pct', 'rainfall_mm', 'wind_speed_mps', 'solar_index']:
        if col in df.columns:
            df[col] = df[col].interpolate(method='linear')
            # Fill any remaining edge NaNs with forward/backward fill
            df[col] = df[col].ffill().bfill()

    # 3. Clamp solar_index to [0, 1]
    if 'solar_index' in df.columns:
        df['solar_index'] = df['solar_index'].clip(0.0, 1.0)

    # 4. Ensure non-negative rainfall
    if 'rainfall_mm' in df.columns:
        df['rainfall_mm'] = df['rainfall_mm'].clip(lower=0.0)

    # Documentation note: 85mm rainfall on Mar 26 retained as plausible extreme event.
    return df


def load_and_clean_soil_data(filepath):
    """
    Load and clean the soil sensor dataset.

    Cleaning steps:
    1. Handle sensor_status == 'CHECK' by setting pump_flow to NaN for those rows.
    2. Flag and interpolate unrealistic soil moisture values (<15% — sensor fault).
       Known anomaly: Zone_B 8.5% on Mar 25 is a documented sensor fault.
    3. Flag and interpolate tank_level spikes above capacity (~5000L).
       Known anomaly: Zone_C 9900L on Mar 14 is a documented sensor spike.
    4. Interpolate missing soil_moisture_pct values (Zone_B on Mar 06).

    Args:
        filepath: Path to soil_sensor_data.csv.

    Returns:
        pd.DataFrame: Cleaned soil sensor data.
    """
    df = pd.read_csv(filepath, na_values=["NA", "", "nan"])

    # Parse timestamps
    df['timestamp'] = pd.to_datetime(df['timestamp'])

    # 1. Handle CHECK sensor status — mark pump_flow as unreliable
    check_rows = df['sensor_status'] == 'CHECK'
    df.loc[check_rows, 'pump_flow_lpm'] = np.nan

    # 2. Flag unrealistic soil moisture (<15% is likely sensor fault)
    MOISTURE_FAULT_THRESHOLD = 15.0
    moisture_faults = df['soil_moisture_pct'] < MOISTURE_FAULT_THRESHOLD
    df.loc[moisture_faults, 'soil_moisture_pct'] = np.nan

    # 3. Flag tank_level spikes above capacity
    TANK_CAPACITY = 5000.0
    tank_spikes = df['tank_level_liters'] > TANK_CAPACITY
    df.loc[tank_spikes, 'tank_level_liters'] = np.nan

    # 4. Interpolate missing values per zone (preserving zone structure)
    numeric_cols = ['soil_moisture_pct', 'tank_level_liters', 'pump_flow_lpm', 'pump_power_watts']
    for zone in df['zone_id'].unique():
        zone_mask = df['zone_id'] == zone
        for col in numeric_cols:
            if col in df.columns:
                zone_series = df.loc[zone_mask, col].copy()
                zone_series = zone_series.interpolate(method='linear')
                zone_series = zone_series.ffill().bfill()
                df.loc[zone_mask, col] = zone_series

    return df


def load_crop_parameters(filepath):
    """
    Load crop zone parameters (no cleaning needed — reference data).

    Returns a DataFrame with: zone_id, crop_type, area_m2,
    min_moisture_pct, target_moisture_pct, field_capacity_pct,
    drainage_coefficient.

    Args:
        filepath: Path to crop_zone_parameters.csv.

    Returns:
        pd.DataFrame: Crop zone parameter data.
    """
    return pd.read_csv(filepath)


def get_zone_params(params_df, zone_id):
    """
    Extract parameters for a specific zone as a dictionary.

    Args:
        params_df: DataFrame from load_crop_parameters().
        zone_id: Zone identifier (e.g., 'Zone_A').

    Returns:
        dict: Zone parameters including min_moisture_pct, target_moisture_pct,
              field_capacity_pct, drainage_coefficient.
    """
    row = params_df[params_df['zone_id'] == zone_id].iloc[0]
    return row.to_dict()


# ============================================================================
# Outlier Detection
# ============================================================================

def detect_outliers_iqr(series):
    """
    Detect outliers using the Interquartile Range (IQR) method.

    Outlier boundaries: [Q1 - 1.5*IQR, Q3 + 1.5*IQR].

    Args:
        series: Pandas Series of numeric values.

    Returns:
        pd.Series: Subset of values flagged as outliers.
    """
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr
    return series[(series < lower_bound) | (series > upper_bound)]


def detect_outliers_zscore(series, threshold=3.0):
    """
    Detect outliers using the Z-Score method.

    Flags values more than `threshold` standard deviations from the mean.

    Args:
        series: Pandas Series of numeric values.
        threshold: Z-score cutoff (default: 3.0).

    Returns:
        pd.Series: Subset of values flagged as outliers.
    """
    mean = series.mean()
    std = series.std()
    if std == 0:
        return pd.Series(dtype=series.dtype)
    z_scores = np.abs((series - mean) / std)
    return series[z_scores > threshold]


# ============================================================================
# Cleaning Report
# ============================================================================

def generate_cleaning_report(raw_weather_path, raw_soil_path):
    """
    Generate a summary report of all cleaning operations performed.

    Compares raw data against cleaning rules and produces a structured
    report of anomalies detected and actions taken.

    Args:
        raw_weather_path: Path to raw weather CSV.
        raw_soil_path: Path to raw soil sensor CSV.

    Returns:
        dict: Cleaning report with keys:
            - 'weather_issues': list of dicts describing each issue
            - 'soil_issues': list of dicts describing each issue
            - 'total_values_cleaned': int
    """
    report = {'weather_issues': [], 'soil_issues': [], 'total_values_cleaned': 0}

    # Analyze weather data
    w_raw = pd.read_csv(raw_weather_path, na_values=["NA", "", "nan"])

    # Temperature outliers
    temp_outliers = w_raw[w_raw['temperature_c'] > 38.0]
    if len(temp_outliers) > 0:
        for _, row in temp_outliers.iterrows():
            report['weather_issues'].append({
                'column': 'temperature_c', 'date': row.get('date', 'N/A'),
                'value': row['temperature_c'],
                'action': 'Replaced with NaN → interpolated (exceeds Kenya max 38°C)'
            })
            report['total_values_cleaned'] += 1

    # Missing values in weather
    for col in ['rainfall_mm', 'humidity_pct', 'temperature_c']:
        missing = w_raw[col].isna().sum()
        if missing > 0:
            report['weather_issues'].append({
                'column': col, 'missing_count': int(missing),
                'action': 'Linear interpolation applied'
            })
            report['total_values_cleaned'] += missing

    # Analyze soil data
    s_raw = pd.read_csv(raw_soil_path, na_values=["NA", "", "nan"])

    # Moisture faults
    moisture_faults = s_raw[s_raw['soil_moisture_pct'] < 15.0]
    if len(moisture_faults) > 0:
        for _, row in moisture_faults.iterrows():
            report['soil_issues'].append({
                'column': 'soil_moisture_pct', 'zone': row.get('zone_id', 'N/A'),
                'timestamp': str(row.get('timestamp', 'N/A')),
                'value': row['soil_moisture_pct'],
                'action': 'Replaced with NaN → interpolated (sensor fault, <15%)'
            })
            report['total_values_cleaned'] += 1

    # Tank level spikes
    tank_spikes = s_raw[s_raw['tank_level_liters'] > 5000.0]
    if len(tank_spikes) > 0:
        for _, row in tank_spikes.iterrows():
            report['soil_issues'].append({
                'column': 'tank_level_liters', 'zone': row.get('zone_id', 'N/A'),
                'timestamp': str(row.get('timestamp', 'N/A')),
                'value': row['tank_level_liters'],
                'action': 'Replaced with NaN → interpolated (exceeds 5000L capacity)'
            })
            report['total_values_cleaned'] += 1

    # CHECK sensor status
    check_rows = s_raw[s_raw['sensor_status'] == 'CHECK']
    if len(check_rows) > 0:
        for _, row in check_rows.iterrows():
            report['soil_issues'].append({
                'column': 'sensor_status', 'zone': row.get('zone_id', 'N/A'),
                'timestamp': str(row.get('timestamp', 'N/A')),
                'action': 'pump_flow_lpm set to NaN → interpolated (CHECK status)'
            })
            report['total_values_cleaned'] += 1

    # Missing soil moisture
    missing_moisture = s_raw['soil_moisture_pct'].isna().sum()
    if missing_moisture > 0:
        report['soil_issues'].append({
            'column': 'soil_moisture_pct', 'missing_count': int(missing_moisture),
            'action': 'Per-zone linear interpolation applied'
        })
        report['total_values_cleaned'] += missing_moisture

    return report
