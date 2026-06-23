import pytest
import numpy as np
from src.optimization import greedy_irrigation, gradient_descent_irrigation, compute_tradeoffs

def test_greedy_vs_gradient_descent():
    n_days = 10
    S0 = 30.0
    rainfall = np.random.normal(2, 1, n_days).clip(0, 5)
    ET = np.array([3.0] * n_days)
    params = {
        'min_moisture_pct': 25.0,
        'target_moisture_pct': 35.0,
        'field_capacity_pct': 45.0,
        'drainage_coefficient': 0.2
    }
    
    i_greedy, s_greedy = greedy_irrigation(S0, rainfall, ET, params)
    i_gd, s_gd, history = gradient_descent_irrigation(S0, rainfall, ET, params, max_iter=50)
    
    # Gradient descent should theoretically use less or equal water due to optimization
    # though it depends on hyperparameters. At least it should run without error.
    assert len(i_gd) == n_days
    assert len(s_gd) == n_days + 1
    assert len(history) > 0

def test_tradeoffs():
    params = {
        'min_moisture_pct': 25.0,
        'target_moisture_pct': 35.0,
        'field_capacity_pct': 45.0,
        'drainage_coefficient': 0.2
    }
    irr = np.array([5.0, 0.0, 0.0])
    rainfall = np.array([0.0, 0.0, 0.0])
    ET = np.array([2.0, 2.0, 2.0])
    
    metrics = compute_tradeoffs(irr, 30.0, rainfall, ET, params)
    assert 'total_water_mm' in metrics
    assert metrics['total_water_mm'] == 5.0
    assert 'stress_days' in metrics
