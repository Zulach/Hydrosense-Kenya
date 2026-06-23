import pytest
import numpy as np
from src.simulation import water_balance_step, simulate_euler, simulate_rk4, compute_et, monte_carlo_simulation

def test_compute_et_non_negative():
    # Test that ET is never negative
    et = compute_et(T=5.0, W=0.1, Solar=0.1, H=99.0)
    assert et >= 0.0

def test_water_balance_no_inputs():
    # S=30, R=0, I=0, ET=4, FC=40, D=0.18 -> S_next = 26
    S_next = water_balance_step(S=30.0, R=0.0, I=0.0, ET=4.0, fc=40.0, d_coeff=0.18)
    assert pytest.approx(S_next, abs=1e-6) == 26.0

def test_water_balance_saturation():
    # S=38, R=10, I=0, ET=3, FC=40, D=0.18 
    # S_before = 38+10-3 = 45
    # Drainage = (45 - 40) * 0.18 = 0.9
    # S_next = 45 - 0.9 = 44.1
    S_next = water_balance_step(S=38.0, R=10.0, I=0.0, ET=3.0, fc=40.0, d_coeff=0.18)
    assert pytest.approx(S_next, abs=1e-6) == 44.1

def test_simulate_euler_conservation():
    S0 = 30.0
    rainfall = np.array([5.0, 0.0, 10.0])
    ET = np.array([3.0, 3.0, 3.0])
    irr = np.array([0.0, 5.0, 0.0])
    fc = 100.0 # No drainage for simplicity
    d_coeff = 0.0
    
    S = simulate_euler(S0, rainfall, ET, irr, fc, d_coeff)
    assert np.allclose(S, [30.0, 32.0, 34.0, 41.0])

def test_simulate_rk4_vs_euler():
    # For small steps with linear dynamics, they should be very close
    S0 = 30.0
    rainfall = np.array([2.0] * 10)
    ET = np.array([1.0] * 10)
    irr = np.zeros(10)
    fc = 50.0
    d_coeff = 0.1
    
    S_euler = simulate_euler(S0, rainfall, ET, irr, fc, d_coeff)
    S_rk4 = simulate_rk4(S0, rainfall, ET, irr, fc, d_coeff)
    
    assert np.allclose(S_euler, S_rk4, rtol=1e-3)

def test_monte_carlo_reproducibility():
    S0 = 30.0
    n_days = 5
    mean_R = 5.0
    std_R = 2.0
    ET = np.array([3.0] * n_days)
    fc = 40.0
    d_coeff = 0.2
    
    res1 = monte_carlo_simulation(S0, n_days, mean_R, std_R, ET, fc, d_coeff, n_scenarios=10, seed=42)
    res2 = monte_carlo_simulation(S0, n_days, mean_R, std_R, ET, fc, d_coeff, n_scenarios=10, seed=42)
    
    assert np.array_equal(res1, res2)

def test_monte_carlo_scenarios_count():
    S0 = 30.0
    n_days = 5
    mean_R = 5.0
    std_R = 2.0
    ET = np.array([3.0] * n_days)
    fc = 40.0
    d_coeff = 0.2
    
    res = monte_carlo_simulation(S0, n_days, mean_R, std_R, ET, fc, d_coeff, n_scenarios=100)
    assert res.shape == (100, 6)
