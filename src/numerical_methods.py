"""
numerical_methods.py — Core Numerical Methods Engine for HydroSense-Kenya

Implements root-finding, numerical differentiation, numerical integration,
and linear-system solvers from scratch. SciPy/NumPy are used only for
array operations; all algorithms are manual implementations.

Reference: ICS 2207 Capstone Project Specification, Level 3.
"""

import numpy as np


# ============================================================================
# Root-Finding Methods
# ============================================================================

def bisection(f, a, b, tol=1e-6, max_iter=100, return_history=False):
    """
    Find root of f in [a, b] using the Bisection Method.

    The bisection method repeatedly halves the interval [a, b] and selects
    the sub-interval where the sign change occurs. Guaranteed to converge
    if f is continuous and f(a)*f(b) < 0 (Intermediate Value Theorem).

    Convergence rate: Linear, O(log2((b-a)/tol)) iterations.

    Args:
        f: Continuous function to find root for.
        a, b: Interval endpoints where f(a)*f(b) < 0.
        tol: Tolerance for convergence (default: 1e-6).
        max_iter: Maximum number of iterations (default: 100).
        return_history: If True, return iteration history for convergence analysis.

    Returns:
        tuple: (root, iterations) or (root, iterations, history) if return_history=True.
               history is a list of dicts with keys 'iter', 'a', 'b', 'mid', 'f_mid', 'error'.
    """
    if f(a) * f(b) >= 0:
        raise ValueError(
            "f(a) and f(b) must have opposite signs (Intermediate Value Theorem). "
            f"Got f({a})={f(a):.6e}, f({b})={f(b):.6e}"
        )

    history = []

    for i in range(max_iter):
        mid = (a + b) / 2.0
        f_mid = f(mid)
        error = (b - a) / 2.0

        if return_history:
            history.append({
                'iter': i + 1, 'a': a, 'b': b,
                'mid': mid, 'f_mid': f_mid, 'error': error
            })

        if abs(f_mid) < tol or error < tol:
            if return_history:
                return mid, i + 1, history
            return mid, i + 1

        if f(a) * f_mid < 0:
            b = mid
        else:
            a = mid

    if return_history:
        return (a + b) / 2.0, max_iter, history
    return (a + b) / 2.0, max_iter


def newton_raphson(f, df, x0, tol=1e-6, max_iter=50, return_history=False):
    """
    Find root of f using the Newton-Raphson Method.

    Uses the tangent line approximation: x_{n+1} = x_n - f(x_n)/f'(x_n).
    Converges quadratically near the root when f'(root) != 0.

    Convergence rate: Quadratic (order 2) near simple roots.

    Args:
        f: Function to find root for.
        df: Derivative of f.
        x0: Initial guess.
        tol: Tolerance for convergence (default: 1e-6).
        max_iter: Maximum number of iterations (default: 50).
        return_history: If True, return iteration history.

    Returns:
        tuple: (root, iterations) or (root, iterations, history).
    """
    x = x0
    history = []

    for i in range(max_iter):
        fx = f(x)

        if return_history:
            history.append({
                'iter': i + 1, 'x': x, 'f_x': fx, 'error': abs(fx)
            })

        if abs(fx) < tol:
            if return_history:
                return x, i + 1, history
            return x, i + 1

        dfx = df(x)
        if abs(dfx) < 1e-12:
            raise ValueError(
                f"Derivative too small at x={x:.6e} (df={dfx:.6e}); "
                "Newton-Raphson failed to converge."
            )

        x = x - fx / dfx

    if return_history:
        return x, max_iter, history
    return x, max_iter


def secant_method(f, x0, x1, tol=1e-6, max_iter=50, return_history=False):
    """
    Find root of f using the Secant Method.

    Approximates the derivative using a finite-difference secant line
    through the two most recent iterates. Does not require an analytical
    derivative, unlike Newton-Raphson.

    Convergence rate: Super-linear (order ≈ 1.618, the golden ratio).

    Args:
        f: Function to find root for.
        x0, x1: Two initial guesses (need not bracket the root).
        tol: Tolerance for convergence (default: 1e-6).
        max_iter: Maximum number of iterations (default: 50).
        return_history: If True, return iteration history.

    Returns:
        tuple: (root, iterations) or (root, iterations, history).
    """
    history = []

    for i in range(max_iter):
        f0, f1 = f(x0), f(x1)

        if return_history:
            history.append({
                'iter': i + 1, 'x0': x0, 'x1': x1,
                'f_x1': f1, 'error': abs(f1)
            })

        if abs(f1) < tol:
            if return_history:
                return x1, i + 1, history
            return x1, i + 1

        denominator = f1 - f0
        if abs(denominator) < 1e-12:
            raise ValueError(
                f"Division by zero in secant method at iteration {i+1}: "
                f"f(x0)={f0:.6e}, f(x1)={f1:.6e}"
            )

        x_new = x1 - f1 * (x1 - x0) / denominator
        x0, x1 = x1, x_new

    if return_history:
        return x1, max_iter, history
    return x1, max_iter


# ============================================================================
# Numerical Differentiation
# ============================================================================

def forward_difference(S, h=1.0):
    """
    Compute numerical derivative using Forward Difference Method.

    Formula: f'(x_i) ≈ (f(x_{i+1}) - f(x_i)) / h
    Accuracy: O(h) — first-order accurate.

    Args:
        S: NumPy array of function values (uniformly spaced).
        h: Spacing between points (default: 1.0).

    Returns:
        NumPy array: Approximate derivatives (same length as S).
                     Last point uses backward difference as fallback.
    """
    n = len(S)
    dS = np.zeros_like(S, dtype=float)

    if n > 1:
        dS[:-1] = (S[1:] - S[:-1]) / h
        # Last point: backward difference as fallback
        dS[-1] = (S[-1] - S[-2]) / h

    return dS


def backward_difference(S, h=1.0):
    """
    Compute numerical derivative using Backward Difference Method.

    Formula: f'(x_i) ≈ (f(x_i) - f(x_{i-1})) / h
    Accuracy: O(h) — first-order accurate.

    Args:
        S: NumPy array of function values (uniformly spaced).
        h: Spacing between points (default: 1.0).

    Returns:
        NumPy array: Approximate derivatives (same length as S).
                     First point uses forward difference as fallback.
    """
    n = len(S)
    dS = np.zeros_like(S, dtype=float)

    if n > 1:
        dS[1:] = (S[1:] - S[:-1]) / h
        # First point: forward difference as fallback
        dS[0] = (S[1] - S[0]) / h

    return dS


def central_difference(S, h=1.0):
    """
    Compute numerical derivative using Central Difference Method.

    Formula: f'(x_i) ≈ (f(x_{i+1}) - f(x_{i-1})) / (2h)
    Accuracy: O(h²) — second-order accurate (more precise than forward/backward).

    Args:
        S: NumPy array of function values (uniformly spaced).
        h: Spacing between points (default: 1.0).

    Returns:
        NumPy array: Approximate derivatives (same length as S).
                     Boundary points use forward/backward difference.
    """
    n = len(S)
    dS = np.zeros_like(S, dtype=float)

    # Interior points: central difference
    if n > 2:
        dS[1:-1] = (S[2:] - S[:-2]) / (2 * h)

    # Boundary points: forward/backward difference
    if n > 1:
        dS[0] = (S[1] - S[0]) / h        # forward
        dS[-1] = (S[-1] - S[-2]) / h      # backward

    return dS


# ============================================================================
# Numerical Integration
# ============================================================================

def trapezoidal_rule(y, dx=1.0):
    """
    Approximate the definite integral using the Composite Trapezoidal Rule.

    Formula: ∫f dx ≈ (dx/2) * [f(x_0) + 2∑f(x_i) + f(x_n)]
    Accuracy: O(dx²) — exact for linear functions.

    Args:
        y: NumPy array of function values at uniformly spaced points.
        dx: Spacing between points (default: 1.0).

    Returns:
        float: Approximate integral value.
    """
    if len(y) < 2:
        return 0.0
    return (dx / 2.0) * (y[0] + 2 * np.sum(y[1:-1]) + y[-1])


def simpsons_rule(y, dx=1.0):
    """
    Approximate the definite integral using Simpson's 1/3 Rule.

    Formula: ∫f dx ≈ (dx/3) * [f(x_0) + 4∑f(x_odd) + 2∑f(x_even) + f(x_n)]
    Requires an odd number of points (even number of intervals).
    Accuracy: O(dx⁴) — exact for polynomials up to degree 3.

    If the number of points is even, applies Simpson's rule to all but the
    last interval, and uses the trapezoidal rule for the remaining interval.

    Args:
        y: NumPy array of function values at uniformly spaced points.
        dx: Spacing between points (default: 1.0).

    Returns:
        float: Approximate integral value.
    """
    n = len(y)
    if n < 3:
        return trapezoidal_rule(y, dx)

    # If even number of points, use Simpson for n-1 points + trapezoidal for last
    if n % 2 == 0:
        integral = simpsons_rule(y[:-1], dx)
        integral += (dx / 2.0) * (y[-2] + y[-1])
        return integral

    return (dx / 3.0) * (y[0] + 4 * np.sum(y[1:-1:2]) + 2 * np.sum(y[2:-2:2]) + y[-1])


# ============================================================================
# Linear System Solvers
# ============================================================================

def gaussian_elimination(A, b):
    """
    Solve Ax = b using Gaussian Elimination with partial pivoting.

    Reduces the augmented matrix [A|b] to row-echelon form, then
    performs back-substitution to find the solution vector.

    Complexity: O(n³) for an n×n system.

    Args:
        A: Coefficient matrix (n×n NumPy array).
        b: Right-hand-side vector (n, NumPy array).

    Returns:
        NumPy array: Solution vector x.

    Raises:
        ValueError: If the matrix is singular or near-singular.
    """
    A = A.astype(float).copy()
    b = b.astype(float).copy()
    n = len(b)

    # Augment A with b
    augmented = np.column_stack((A, b))

    # Forward elimination with partial pivoting
    for i in range(n):
        # Find pivot (row with largest absolute value in column i)
        max_row = i + np.argmax(np.abs(augmented[i:, i]))
        if abs(augmented[max_row, i]) < 1e-12:
            raise ValueError("Matrix is singular or near-singular.")

        # Swap rows
        augmented[[i, max_row]] = augmented[[max_row, i]]

        # Eliminate below pivot
        for j in range(i + 1, n):
            factor = augmented[j, i] / augmented[i, i]
            augmented[j, i:] -= factor * augmented[i, i:]

    # Back-substitution
    x = np.zeros(n)
    for i in range(n - 1, -1, -1):
        x[i] = (augmented[i, -1] - np.dot(augmented[i, i+1:n], x[i+1:n])) / augmented[i, i]

    return x


def lu_decomposition(A):
    """
    Perform LU Decomposition with partial pivoting: PA = LU.

    Decomposes matrix A into a lower-triangular matrix L, an upper-triangular
    matrix U, and a permutation matrix P such that PA = LU.

    Complexity: O(n³) for decomposition, O(n²) per solve.

    Args:
        A: Square coefficient matrix (n×n NumPy array).

    Returns:
        tuple: (L, U, P) — lower triangular, upper triangular, permutation matrices.
    """
    n = A.shape[0]
    L = np.eye(n)
    U = A.astype(float).copy()
    P = np.eye(n)

    for i in range(n):
        # Partial pivoting
        max_row = i + np.argmax(np.abs(U[i:, i]))
        if abs(U[max_row, i]) < 1e-12:
            raise ValueError("Matrix is singular or near-singular; LU decomposition failed.")

        if max_row != i:
            # Swap rows in U and P
            U[[i, max_row]] = U[[max_row, i]]
            P[[i, max_row]] = P[[max_row, i]]
            # Swap already-computed L entries (below diagonal, columns < i)
            if i > 0:
                L[[i, max_row], :i] = L[[max_row, i], :i]

        # Elimination
        for j in range(i + 1, n):
            factor = U[j, i] / U[i, i]
            L[j, i] = factor
            U[j, i:] -= factor * U[i, i:]

    return L, U, P


def lu_solve(L, U, P, b):
    """
    Solve Ax = b using pre-computed LU decomposition (PA = LU).

    1. Compute Pb (apply permutation).
    2. Forward substitution: Ly = Pb.
    3. Back substitution: Ux = y.

    Args:
        L, U, P: Output of lu_decomposition().
        b: Right-hand-side vector.

    Returns:
        NumPy array: Solution vector x.
    """
    n = len(b)
    b = b.astype(float)

    # Apply permutation
    Pb = P @ b

    # Forward substitution: Ly = Pb
    y = np.zeros(n)
    for i in range(n):
        y[i] = Pb[i] - np.dot(L[i, :i], y[:i])

    # Back substitution: Ux = y
    x = np.zeros(n)
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - np.dot(U[i, i+1:], x[i+1:])) / U[i, i]

    return x
