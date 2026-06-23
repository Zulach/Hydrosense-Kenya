"""
visualization.py — Scientific Visualization for HydroSense-Kenya

Provides 8+ publication-quality plotting functions for water balance,
numerical methods, simulation, and optimization analysis.

Reference: ICS 2207 Capstone Project Specification, Levels 3–5.
"""

import matplotlib.pyplot as plt
import numpy as np


# ============================================================================
# Color Palette and Style
# ============================================================================

COLORS = {
    'moisture': '#0d9488',      # teal
    'rainfall': '#38bdf8',      # sky blue
    'et': '#f97316',            # orange
    'irrigation': '#6366f1',    # indigo
    'threshold_min': '#ef4444', # red
    'threshold_target': '#22c55e',  # green
    'threshold_fc': '#3b82f6',  # blue
    'mc_line': '#94a3b8',       # slate
    'mc_mean': '#1e40af',       # dark blue
    'deficit': '#dc2626',       # red
    'surplus': '#16a34a',       # green
}


def _apply_style(ax, title, xlabel, ylabel):
    """Apply consistent styling to an axes."""
    ax.set_title(title, fontsize=13, fontweight='bold', pad=10)
    ax.set_xlabel(xlabel, fontsize=11)
    ax.set_ylabel(ylabel, fontsize=11)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.legend(fontsize=9, loc='best')


# ============================================================================
# Plot 1: Soil Moisture Over Time
# ============================================================================

def plot_moisture(days, moisture_levels, thresholds=None,
                  title="Soil Moisture Over Time", ax=None):
    """
    Plot soil moisture trajectory with threshold lines.

    Args:
        days: Array of day indices or dates.
        moisture_levels: Array of soil moisture values (%).
        thresholds: dict with optional keys 'min', 'target', 'fc'.
        title: Plot title.
        ax: Optional matplotlib Axes. If None, creates a new figure.

    Returns:
        matplotlib.axes.Axes: The axes object.
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(12, 5))

    ax.plot(days, moisture_levels, label="Soil Moisture (%)",
            color=COLORS['moisture'], linewidth=2, marker='o', markersize=3)

    if thresholds:
        if 'min' in thresholds:
            ax.axhline(y=thresholds['min'], color=COLORS['threshold_min'],
                       linestyle='--', linewidth=1.5, label=f"Min Threshold ({thresholds['min']}%)")
        if 'target' in thresholds:
            ax.axhline(y=thresholds['target'], color=COLORS['threshold_target'],
                       linestyle='--', linewidth=1.5, label=f"Target ({thresholds['target']}%)")
        if 'fc' in thresholds:
            ax.axhline(y=thresholds['fc'], color=COLORS['threshold_fc'],
                       linestyle=':', linewidth=1.5, label=f"Field Capacity ({thresholds['fc']}%)")

    _apply_style(ax, title, "Day", "Moisture (%)")
    return ax


# ============================================================================
# Plot 2: Rainfall vs Evapotranspiration
# ============================================================================

def plot_rainfall_and_et(days, rainfall, et, ax=None):
    """
    Plot daily rainfall vs evapotranspiration to highlight water deficit periods.

    Args:
        days: Array of day indices or dates.
        rainfall: Array of daily rainfall values (mm).
        et: Array of daily ET values (mm).
        ax: Optional matplotlib Axes.

    Returns:
        matplotlib.axes.Axes: The axes object.
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(12, 5))

    ax.bar(days, rainfall, color=COLORS['rainfall'], alpha=0.6,
           label="Rainfall (mm)", width=0.8)
    ax.plot(days, et, color=COLORS['et'], marker='o', markersize=4,
            linewidth=2, label="ET (mm)")

    _apply_style(ax, "Daily Rainfall vs Evapotranspiration", "Day", "Water Depth (mm)")
    return ax


# ============================================================================
# Plot 3: Monte Carlo Scenarios
# ============================================================================

def plot_monte_carlo(results, threshold=None, ax=None):
    """
    Plot Monte Carlo scenarios as spaghetti plot with mean and distribution.

    Args:
        results: Array of shape (n_scenarios, n_days+1).
        threshold: Optional minimum moisture threshold for reference line.
        ax: Optional tuple of (ax1, ax2) Axes, or None.

    Returns:
        tuple: (ax1, ax2) axes objects.
    """
    if ax is None:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 5))
    else:
        ax1, ax2 = ax

    # Spaghetti plot (sample to avoid overplotting)
    n_plot = min(200, len(results))
    for i in range(n_plot):
        ax1.plot(results[i], color=COLORS['mc_line'], alpha=0.08, linewidth=0.5)
    ax1.plot(np.mean(results, axis=0), color=COLORS['mc_mean'],
             linewidth=2.5, label="Mean Scenario")

    # Confidence bands
    p5 = np.percentile(results, 5, axis=0)
    p95 = np.percentile(results, 95, axis=0)
    ax1.fill_between(range(results.shape[1]), p5, p95,
                     alpha=0.15, color=COLORS['mc_mean'], label="90% CI")

    if threshold is not None:
        ax1.axhline(y=threshold, color=COLORS['threshold_min'],
                    linestyle='--', linewidth=1.5, label=f"Min Threshold ({threshold}%)")

    _apply_style(ax1, f"Monte Carlo Scenarios (n={len(results)})", "Day", "Moisture (%)")

    # Histogram of final moisture
    final_m = results[:, -1]
    ax2.hist(final_m, bins=30, color=COLORS['moisture'], edgecolor='white',
             alpha=0.8, density=True)
    ax2.axvline(x=np.mean(final_m), color=COLORS['mc_mean'],
                linestyle='--', linewidth=2, label=f"Mean = {np.mean(final_m):.1f}%")
    _apply_style(ax2, "Distribution of Final Moisture", "Moisture (%)", "Density")

    plt.tight_layout()
    return ax1, ax2


# ============================================================================
# Plot 4: Correlation Heatmap
# ============================================================================

def plot_correlation_heatmap(df, ax=None):
    """
    Plot correlation heatmap for weather/sensor variables.

    Args:
        df: DataFrame with numeric columns.
        ax: Optional matplotlib Axes.

    Returns:
        matplotlib.axes.Axes: The axes object.
    """
    import seaborn as sns

    if ax is None:
        fig, ax = plt.subplots(figsize=(9, 7))

    numeric_df = df.select_dtypes(include=[np.number])
    corr = numeric_df.corr()
    sns.heatmap(corr, annot=True, cmap='RdYlBu_r', fmt='.2f',
                linewidths=0.5, ax=ax, vmin=-1, vmax=1,
                square=True, cbar_kws={'shrink': 0.8})
    ax.set_title("Variable Correlation Heatmap", fontsize=13, fontweight='bold', pad=10)
    return ax


# ============================================================================
# Plot 5: Water Deficit Analysis
# ============================================================================

def plot_water_deficit(days, rainfall, et, ax=None):
    """
    Plot daily water deficit/surplus (Rainfall - ET) as a diverging bar chart.

    Positive values indicate surplus; negative values indicate deficit requiring
    irrigation or moisture drawdown.

    Args:
        days: Array of day indices or dates.
        rainfall: Array of daily rainfall values (mm).
        et: Array of daily ET values (mm).
        ax: Optional matplotlib Axes.

    Returns:
        matplotlib.axes.Axes: The axes object.
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(12, 5))

    deficit = np.array(rainfall) - np.array(et)
    colors = [COLORS['surplus'] if d >= 0 else COLORS['deficit'] for d in deficit]

    ax.bar(days, deficit, color=colors, alpha=0.7, width=0.8, edgecolor='white')
    ax.axhline(y=0, color='black', linewidth=0.8)
    ax.fill_between(days, 0, deficit, where=np.array(deficit) < 0,
                    alpha=0.1, color=COLORS['deficit'])

    _apply_style(ax, "Daily Water Deficit (Rainfall − ET)", "Day", "Deficit (mm)")
    ax.legend(['Zero line', 'Surplus days', 'Deficit days'],
              fontsize=9, loc='best')
    return ax


# ============================================================================
# Plot 6: Root-Finding Convergence Comparison
# ============================================================================

def plot_convergence(histories, method_names=None, ax=None):
    """
    Plot convergence comparison of different root-finding methods.

    Shows error vs iteration for each method to compare convergence rates
    (linear vs quadratic vs super-linear).

    Args:
        histories: List of iteration history lists (from return_history=True).
        method_names: List of method name strings.
        ax: Optional matplotlib Axes.

    Returns:
        matplotlib.axes.Axes: The axes object.
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(10, 6))

    if method_names is None:
        method_names = [f"Method {i+1}" for i in range(len(histories))]

    colors_list = ['#ef4444', '#3b82f6', '#22c55e', '#f97316']

    for idx, (history, name) in enumerate(zip(histories, method_names)):
        iters = [h['iter'] for h in history]
        errors = [h['error'] for h in history]
        color = colors_list[idx % len(colors_list)]
        ax.semilogy(iters, errors, 'o-', color=color, linewidth=2,
                    markersize=5, label=f"{name} ({iters[-1]} iters)")

    _apply_style(ax, "Root-Finding Convergence Comparison", "Iteration", "Error (log scale)")
    return ax


# ============================================================================
# Plot 7: Euler vs RK4 Comparison
# ============================================================================

def plot_euler_vs_rk4(days, euler_trajectory, rk4_trajectory,
                       thresholds=None, ax=None):
    """
    Compare Euler and RK4 soil moisture simulations.

    Args:
        days: Array of day indices.
        euler_trajectory: Euler method moisture array.
        rk4_trajectory: RK4 method moisture array.
        thresholds: Optional dict with 'min', 'target', 'fc'.
        ax: Optional matplotlib Axes.

    Returns:
        matplotlib.axes.Axes: The axes object.
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(12, 5))

    ax.plot(days, euler_trajectory, color='#ef4444', linewidth=2,
            linestyle='-', marker='s', markersize=3, label="Euler Method")
    ax.plot(days, rk4_trajectory, color='#3b82f6', linewidth=2,
            linestyle='--', marker='o', markersize=3, label="RK4 Method")

    if thresholds:
        if 'min' in thresholds:
            ax.axhline(y=thresholds['min'], color=COLORS['threshold_min'],
                       linestyle=':', linewidth=1, alpha=0.7, label="Min Threshold")

    # Shade difference
    ax.fill_between(days, euler_trajectory, rk4_trajectory,
                    alpha=0.1, color='purple', label="Difference")

    _apply_style(ax, "Euler vs RK4 Soil Moisture Simulation",
                 "Day", "Moisture (%)")
    return ax


# ============================================================================
# Plot 8: Optimized Irrigation Schedule
# ============================================================================

def plot_optimization_schedule(days, irrigation, moisture, thresholds=None, ax=None):
    """
    Plot optimized irrigation schedule alongside resulting moisture trajectory.

    Uses dual y-axes: bars for irrigation, line for moisture.

    Args:
        days: Array of day indices.
        irrigation: Array of daily irrigation amounts (mm).
        moisture: Array of soil moisture values (%).
        thresholds: Optional dict with 'min', 'target', 'fc'.
        ax: Optional matplotlib Axes.

    Returns:
        tuple: (ax1, ax2) — left and right y-axes.
    """
    if ax is None:
        fig, ax1 = plt.subplots(figsize=(12, 5))
    else:
        ax1 = ax

    # Irrigation bars on left axis
    ax1.bar(days[:len(irrigation)], irrigation, color=COLORS['irrigation'],
            alpha=0.5, width=0.8, label="Irrigation (mm)")
    ax1.set_xlabel("Day", fontsize=11)
    ax1.set_ylabel("Irrigation (mm)", fontsize=11, color=COLORS['irrigation'])
    ax1.tick_params(axis='y', labelcolor=COLORS['irrigation'])

    # Moisture line on right axis
    ax2 = ax1.twinx()
    ax2.plot(days[:len(moisture)], moisture, color=COLORS['moisture'],
             linewidth=2, marker='o', markersize=3, label="Soil Moisture (%)")

    if thresholds:
        if 'min' in thresholds:
            ax2.axhline(y=thresholds['min'], color=COLORS['threshold_min'],
                        linestyle='--', linewidth=1.5, alpha=0.7,
                        label=f"Min ({thresholds['min']}%)")
        if 'target' in thresholds:
            ax2.axhline(y=thresholds['target'], color=COLORS['threshold_target'],
                        linestyle='--', linewidth=1.5, alpha=0.7,
                        label=f"Target ({thresholds['target']}%)")

    ax2.set_ylabel("Moisture (%)", fontsize=11, color=COLORS['moisture'])
    ax2.tick_params(axis='y', labelcolor=COLORS['moisture'])

    # Combined legend
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper right', fontsize=9)

    ax1.set_title("Optimized Irrigation Schedule",
                  fontsize=13, fontweight='bold', pad=10)
    ax1.grid(True, alpha=0.3, linestyle='--')

    return ax1, ax2
