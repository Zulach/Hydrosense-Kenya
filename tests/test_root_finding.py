import pytest
import numpy as np
from src.numerical_methods import bisection, newton_raphson, secant_method

def test_bisection_simple():
    # f(x) = x - 2, root is 2
    f = lambda x: x - 2.0
    root, iters = bisection(f, 0, 5)
    assert pytest.approx(root, abs=1e-6) == 2.0
    assert iters > 0

def test_bisection_nonlinear():
    # f(x) = x^2 - 4, root is 2 in [0, 5]
    f = lambda x: x**2 - 4.0
    root, iters = bisection(f, 0, 5)
    assert pytest.approx(root, abs=1e-6) == 2.0

def test_bisection_history():
    f = lambda x: x - 2.0
    root, iters, history = bisection(f, 0, 5, return_history=True)
    assert len(history) == iters
    assert 'mid' in history[0]
    assert 'error' in history[0]

def test_newton_simple():
    # f(x) = x - 2, root is 2, f'(x) = 1
    f = lambda x: x - 2.0
    df = lambda x: 1.0
    root, iters = newton_raphson(f, df, 0)
    assert pytest.approx(root, abs=1e-6) == 2.0

def test_newton_nonlinear():
    # f(x) = x^2 - 4, f'(x) = 2x
    f = lambda x: x**2 - 4.0
    df = lambda x: 2 * x
    root, iters = newton_raphson(f, df, 1.0)
    assert pytest.approx(root, abs=1e-6) == 2.0

def test_newton_history():
    f = lambda x: x**2 - 4.0
    df = lambda x: 2 * x
    root, iters, history = newton_raphson(f, df, 1.0, return_history=True)
    assert len(history) == iters
    assert 'x' in history[0]

def test_secant_simple():
    # f(x) = x - 2, root is 2
    f = lambda x: x - 2.0
    root, iters = secant_method(f, 0, 5)
    assert pytest.approx(root, abs=1e-6) == 2.0

def test_secant_nonlinear():
    # f(x) = x^2 - 4, root is 2
    f = lambda x: x**2 - 4.0
    root, iters = secant_method(f, 1.0, 3.0)
    assert pytest.approx(root, abs=1e-6) == 2.0

def test_secant_history():
    f = lambda x: x**2 - 4.0
    root, iters, history = secant_method(f, 1.0, 3.0, return_history=True)
    assert len(history) == iters
    assert 'x1' in history[0]

def test_root_finding_comparison():
    # Compare convergence for f(x) = x^2 - 4
    f = lambda x: x**2 - 4.0
    df = lambda x: 2 * x
    
    _, iters_bis = bisection(f, 0, 5)
    _, iters_newton = newton_raphson(f, df, 1.0)
    _, iters_secant = secant_method(f, 1.0, 3.0)
    
    # Newton usually fastest, Bisection slowest
    assert iters_newton <= iters_secant
    assert iters_secant <= iters_bis
