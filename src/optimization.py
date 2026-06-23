"""
optimization.py — Irrigation Optimization for HydroSense-Kenya

Implements both manual (greedy, gradient descent) and reference (SciPy SLSQP)
optimization strategies for irrigation scheduling. The manual implementations
satisfy the "from scratch" requirement; SciPy is used for verification only.

Reference: ICS 2207 Capstone Project Specification, Level 5.
"""

import numpy as np
from src.simulation import water_balance_step, simulate_euler


# ============================================================================
# Greedy Irrigation Strategy
# ============================================================================

def greedy_irrigation(S0, rainfall, ET, params, dt=1.0):
    """
    Greedy strategy: irrigate just enough to bring moisture back to target
    whenever it drops below the minimum threshold.

    This is a simple reactive rule — it does not look ahead. It serves as
    a baseline to compare against optimized strategies.

    Args:
        S0: Initial soil moisture (%).
        rainfall: Array of daily rainfall (mm).
        ET: Array of daily evapotranspiration (mm).
        params: dict with keys 'min_moisture_pct', 'target_moisture_pct',
                'field_capacity_pct', 'drainage_coefficient'.
        dt: Time step (default: 1.0).

    Returns:
        tuple: (irrigation_schedule, moisture_trajectory).
    """
    S_min = params['min_moisture_pct']
    S_target = params['target_moisture_pct']
    fc = params['field_capacity_pct']
    d_coeff = params['drainage_coefficient']

    n = len(rainfall)
    S = np.zeros(n + 1)
    S[0] = S0
    I = np.zeros(n)

    for t in range(n):
        # Project next-day moisture without irrigation
        S_no_irr = S[t] + rainfall[t] - ET[t]
        if S_no_irr < S_min:
            # Irrigate to reach target
            I[t] = max(0.0, S_target - S_no_irr)

        S[t + 1] = water_balance_step(S[t], rainfall[t], I[t], ET[t], fc, d_coeff)

    return I, S


# ============================================================================
# Gradient Descent Optimizer (Manual Implementation)
# ============================================================================

def gradient_descent_irrigation(S0, rainfall, ET, params, learning_rate=0.5,
                                 max_iter=200, penalty_weight=50.0):
    """
    Optimize irrigation schedule using manual Gradient Descent.

    Objective: minimize total irrigation subject to moisture ≥ S_min.

    The constraint is enforced via a penalty term:
        L = sum(I) + penalty_weight * sum(max(0, S_min - S)²)

    Gradients are approximated via finite differences (numerical gradient).

    Args:
        S0: Initial soil moisture (%).
        rainfall: Array of daily rainfall (mm).
        ET: Array of daily evapotranspiration (mm).
        params: dict with zone parameters.
        learning_rate: Step size for gradient descent (default: 0.5).
        max_iter: Maximum gradient descent iterations (default: 200).
        penalty_weight: Weight for constraint violation penalty (default: 50.0).

    Returns:
        tuple: (optimized_irrigation, moisture_trajectory, optimization_history).
    """
    S_min = params['min_moisture_pct']
    fc = params['field_capacity_pct']
    d_coeff = params['drainage_coefficient']
    n_days = len(rainfall)

    def objective(I_arr):
        """Penalized objective: total water + penalty for constraint violations."""
        S = simulate_euler(S0, rainfall, ET, I_arr, fc, d_coeff)
        total_water = np.sum(I_arr)
        # Penalty for moisture below minimum
        violations = np.maximum(0.0, S_min - S[1:])
        penalty = penalty_weight * np.sum(violations ** 2)
        return total_water + penalty

    def numerical_gradient(I_arr, epsilon=0.1):
        """Compute gradient via central finite differences."""
        grad = np.zeros_like(I_arr)
        f0 = objective(I_arr)
        for i in range(len(I_arr)):
            I_plus = I_arr.copy()
            I_plus[i] += epsilon
            grad[i] = (objective(I_plus) - f0) / epsilon
        return grad

    # Initialize with greedy solution (warm start)
    I_opt, _ = greedy_irrigation(S0, rainfall, ET, params)
    I_opt = I_opt.copy()

    history = []

    for iteration in range(max_iter):
        cost = objective(I_opt)
        history.append({'iter': iteration, 'cost': cost, 'total_irrigation': np.sum(I_opt)})

        grad = numerical_gradient(I_opt)
        I_opt = I_opt - learning_rate * grad

        # Project: keep irrigation non-negative, cap at 30mm/day
        I_opt = np.clip(I_opt, 0.0, 30.0)

        # Check convergence
        if np.linalg.norm(grad) < 1e-4:
            break

    S_opt = simulate_euler(S0, rainfall, ET, I_opt, fc, d_coeff)
    return I_opt, S_opt, history


# ============================================================================
# SciPy Optimizer (Verification Baseline)
# ============================================================================

def optimize_irrigation_scipy(S0, rainfall, ET, params):
    """
    Optimize irrigation using SciPy's SLSQP (for verification only).

    This serves as a reference solution to validate the manual gradient
    descent optimizer. Per the project specification, SciPy should be
    used for verification, not as the primary implementation.

    Args:
        S0: Initial soil moisture (%).
        rainfall: Array of daily rainfall (mm).
        ET: Array of daily evapotranspiration (mm).
        params: dict with zone parameters.

    Returns:
        tuple: (optimized_irrigation, moisture_trajectory).
    """
    from scipy.optimize import minimize

    n_days = len(rainfall)
    S_min = params['min_moisture_pct']
    fc = params['field_capacity_pct']
    d_coeff = params['drainage_coefficient']

    def objective(I_array):
        return np.sum(I_array)

    def constraint_min_moisture(I_array):
        S = simulate_euler(S0, rainfall, ET, I_array, fc, d_coeff)
        return S[1:] - S_min

    # Warm start with greedy
    I0, _ = greedy_irrigation(S0, rainfall, ET, params)

    cons = {'type': 'ineq', 'fun': constraint_min_moisture}
    bounds = [(0, 30)] * n_days

    res = minimize(objective, I0, method='SLSQP', bounds=bounds, constraints=cons)

    if res.success:
        optimized_I = res.x
        S_opt = simulate_euler(S0, rainfall, ET, optimized_I, fc, d_coeff)
        return optimized_I, S_opt
    else:
        # Fallback to greedy if optimization fails
        return greedy_irrigation(S0, rainfall, ET, params)


# ============================================================================
# Trade-off Analysis
# ============================================================================

def compute_tradeoffs(irrigation_schedule, S0, rainfall, ET, params):
    """
    Compute trade-off metrics for a given irrigation schedule.

    Evaluates water use, crop stress, and energy demand to support
    multi-objective decision analysis.

    Args:
        irrigation_schedule: Array of daily irrigation amounts (mm).
        S0: Initial soil moisture (%).
        rainfall: Array of daily rainfall (mm).
        ET: Array of daily evapotranspiration (mm).
        params: dict with zone parameters.

    Returns:
        dict: Trade-off metrics:
            - 'total_water_mm': Total irrigation water used.
            - 'stress_days': Number of days moisture was below minimum.
            - 'mean_excess_moisture': Average moisture above minimum (buffer).
            - 'max_deficit': Maximum amount below minimum threshold.
            - 'irrigation_days': Number of days irrigation was applied.
            - 'water_efficiency': Fraction of water that contributed to
              maintaining above-minimum moisture.
    """
    S_min = params['min_moisture_pct']
    fc = params['field_capacity_pct']
    d_coeff = params['drainage_coefficient']

    S = simulate_euler(S0, rainfall, ET, irrigation_schedule, fc, d_coeff)

    moisture_values = S[1:]  # exclude initial condition
    deficits = np.maximum(0.0, S_min - moisture_values)
    excess = np.maximum(0.0, moisture_values - S_min)

    total_water = np.sum(irrigation_schedule)
    stress_days = int(np.sum(deficits > 0))

    return {
        'total_water_mm': float(total_water),
        'stress_days': stress_days,
        'mean_excess_moisture': float(np.mean(excess)),
        'max_deficit': float(np.max(deficits)),
        'irrigation_days': int(np.sum(irrigation_schedule > 0.01)),
        'water_efficiency': float(np.sum(excess > 0) / max(1, len(moisture_values))),
    }
