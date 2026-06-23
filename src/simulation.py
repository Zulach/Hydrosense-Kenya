"""
simulation.py — Simulation Engine for HydroSense-Kenya

Implements water balance dynamics using Euler and Runge-Kutta 4 (RK4)
methods, along with Monte Carlo simulation for rainfall uncertainty
analysis.

Reference: ICS 2207 Capstone Project Specification, Level 5.
"""

import numpy as np


# ============================================================================
# Evapotranspiration Model
# ============================================================================

def compute_et(T, W, Solar, H):
    """
    Compute daily Evapotranspiration (ET) using simplified empirical model.

    Formula: ET = max(0, 0.12*T + 0.35*W + 2.4*Solar - 0.025*H)

    This is a teaching-scale approximation — not a full agronomic model
    (e.g., Penman-Monteith). It captures the directional relationships
    among temperature, wind, solar radiation, and humidity.

    Args:
        T: Temperature (°C) — scalar or NumPy array.
        W: Wind speed (m/s) — scalar or NumPy array.
        Solar: Solar index (0–1) — scalar or NumPy array.
        H: Humidity (%) — scalar or NumPy array.

    Returns:
        float or np.ndarray: Daily ET estimate (mm/day equivalent).
    """
    val = 0.12 * T + 0.35 * W + 2.4 * Solar - 0.025 * H
    return np.maximum(0.0, val)


# ============================================================================
# Water Balance
# ============================================================================

def water_balance_step(S, R, I, ET, fc, d_coeff):
    """
    Compute one time-step of the soil water balance.

    Model:
        S_before = S_t + R_t + I_t - ET_t
        D_t = max(0, S_before - field_capacity) × drainage_coefficient
        S_{t+1} = max(0, S_before - D_t)

    Args:
        S: Current soil moisture (%).
        R: Rainfall input (mm).
        I: Irrigation input (mm).
        ET: Evapotranspiration loss (mm).
        fc: Field capacity (%).
        d_coeff: Drainage coefficient (0–1).

    Returns:
        float: Soil moisture at next time step.
    """
    S_before = S + R + I - ET
    drainage = np.maximum(0.0, S_before - fc) * d_coeff
    S_next = S_before - drainage
    return np.maximum(0.0, S_next)


# ============================================================================
# ODE Simulation Methods
# ============================================================================

def simulate_euler(S0, rainfall, ET, irrigation, fc, d_coeff, dt=1.0):
    """
    Simulate soil moisture over time using the Forward Euler Method.

    Euler's method is the simplest ODE solver: x_{n+1} = x_n + dt * f(x_n, t_n).
    First-order accurate, conditionally stable (may overshoot for large dt).

    Args:
        S0: Initial soil moisture (%).
        rainfall: Array of daily rainfall values (mm).
        ET: Array of daily evapotranspiration values (mm).
        irrigation: Array of daily irrigation values (mm).
        fc: Field capacity (%).
        d_coeff: Drainage coefficient (0–1).
        dt: Time step in days (default: 1.0).

    Returns:
        np.ndarray: Soil moisture trajectory of length (n+1).
    """
    n = len(rainfall)
    S = np.zeros(n + 1)
    S[0] = S0

    for t in range(n):
        S[t + 1] = water_balance_step(S[t], rainfall[t], irrigation[t], ET[t], fc, d_coeff)

    return S


def simulate_rk4(S0, rainfall, ET, irrigation, fc, d_coeff, dt=1.0):
    """
    Simulate soil moisture over time using the Runge-Kutta 4 (RK4) Method.

    RK4 evaluates the slope at four points per time step, achieving
    fourth-order accuracy. More robust than Euler for nonlinear dynamics.

    The slope function f(S, t) represents the net flux:
        f(S, t) = R(t) + I(t) - ET(t) - drainage(S)

    Since inputs (R, I, ET) are daily averages, the sub-steps share
    the same forcing — only the state S (and hence drainage) varies.

    Args:
        S0: Initial soil moisture (%).
        rainfall: Array of daily rainfall values (mm).
        ET: Array of daily evapotranspiration values (mm).
        irrigation: Array of daily irrigation values (mm).
        fc: Field capacity (%).
        d_coeff: Drainage coefficient (0–1).
        dt: Time step in days (default: 1.0).

    Returns:
        np.ndarray: Soil moisture trajectory of length (n+1).
    """
    n = len(rainfall)
    S = np.zeros(n + 1)
    S[0] = S0

    def flux(s_curr, t_idx):
        """Net water flux for state s_curr at time index t_idx."""
        s_temp = s_curr + rainfall[t_idx] + irrigation[t_idx] - ET[t_idx]
        drain = np.maximum(0.0, s_temp - fc) * d_coeff
        return rainfall[t_idx] + irrigation[t_idx] - ET[t_idx] - drain

    for t in range(n):
        k1 = flux(S[t], t)
        k2 = flux(S[t] + dt / 2 * k1, t)
        k3 = flux(S[t] + dt / 2 * k2, t)
        k4 = flux(S[t] + dt * k3, t)

        S[t + 1] = S[t] + (dt / 6) * (k1 + 2 * k2 + 2 * k3 + k4)
        S[t + 1] = np.maximum(0.0, S[t + 1])

    return S


# ============================================================================
# Monte Carlo Simulation
# ============================================================================

def monte_carlo_simulation(S0, n_days, mean_R, std_R, ET_vals, fc, d_coeff,
                           n_scenarios=1000, seed=None):
    """
    Run Monte Carlo simulation for soil moisture under rainfall uncertainty.

    Generates n_scenarios random rainfall realizations from a normal
    distribution (clipped to ≥0) and simulates soil moisture for each.

    Args:
        S0: Initial soil moisture (%).
        n_days: Number of days to simulate.
        mean_R: Mean daily rainfall (mm).
        std_R: Standard deviation of daily rainfall (mm).
        ET_vals: Array of daily ET values, length n_days.
        fc: Field capacity (%).
        d_coeff: Drainage coefficient (0–1).
        n_scenarios: Number of Monte Carlo scenarios (default: 1000, spec minimum).
        seed: Random seed for reproducibility (default: None).

    Returns:
        np.ndarray: Array of shape (n_scenarios, n_days+1) — one trajectory per row.
    """
    if seed is not None:
        np.random.seed(seed)

    results = np.zeros((n_scenarios, n_days + 1))

    for i in range(n_scenarios):
        # Generate random rainfall scenario (clipped to non-negative)
        rainfall = np.maximum(0.0, np.random.normal(mean_R, std_R, n_days))
        # Zero irrigation for baseline MC analysis
        irr = np.zeros(n_days)
        results[i] = simulate_euler(S0, rainfall, ET_vals, irr, fc, d_coeff)

    return results


def monte_carlo_summary(mc_results, min_moisture):
    """
    Compute summary statistics from Monte Carlo simulation results.

    Args:
        mc_results: Array of shape (n_scenarios, n_days+1) from monte_carlo_simulation().
        min_moisture: Minimum acceptable moisture threshold (%).

    Returns:
        dict: Summary with keys:
            - 'prob_water_shortage': Probability that moisture drops below threshold
              at any point during the simulation.
            - 'expected_min_moisture': Expected minimum moisture across all scenarios.
            - 'worst_case_min_moisture': Worst-case minimum moisture (5th percentile).
            - 'mean_final_moisture': Expected final-day moisture.
            - 'std_final_moisture': Uncertainty in final moisture.
    """
    # For each scenario, find if moisture ever drops below threshold
    min_per_scenario = np.min(mc_results[:, 1:], axis=1)
    shortage_count = np.sum(min_per_scenario < min_moisture)

    return {
        'prob_water_shortage': shortage_count / len(mc_results),
        'expected_min_moisture': np.mean(min_per_scenario),
        'worst_case_min_moisture': np.percentile(min_per_scenario, 5),
        'mean_final_moisture': np.mean(mc_results[:, -1]),
        'std_final_moisture': np.std(mc_results[:, -1]),
    }


# ============================================================================
# Stability Analysis
# ============================================================================

def compare_euler_rk4(S0, rainfall, ET, irrigation, fc, d_coeff):
    """
    Compare Euler and RK4 simulations to analyze stability and accuracy.

    Args:
        S0, rainfall, ET, irrigation, fc, d_coeff: Same as simulate_euler().

    Returns:
        dict: Comparison with keys:
            - 'euler': Euler trajectory.
            - 'rk4': RK4 trajectory.
            - 'max_abs_diff': Maximum absolute difference.
            - 'mean_abs_diff': Mean absolute difference.
            - 'rmse': Root mean square error between methods.
    """
    S_euler = simulate_euler(S0, rainfall, ET, irrigation, fc, d_coeff)
    S_rk4 = simulate_rk4(S0, rainfall, ET, irrigation, fc, d_coeff)

    diff = np.abs(S_euler - S_rk4)

    return {
        'euler': S_euler,
        'rk4': S_rk4,
        'max_abs_diff': np.max(diff),
        'mean_abs_diff': np.mean(diff),
        'rmse': np.sqrt(np.mean(diff ** 2)),
    }
