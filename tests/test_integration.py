import pytest
import numpy as np
from src.numerical_methods import trapezoidal_rule, simpsons_rule

def test_trapezoidal_constant():
    # Integral of f(x)=5 from 0 to 4 is 20
    y = np.array([5.0, 5.0, 5.0, 5.0, 5.0]) # 5 points, dx=1
    assert trapezoidal_rule(y, dx=1.0) == 20.0

def test_trapezoidal_linear():
    # Integral of f(x)=x from 0 to 4 is 8
    y = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    assert trapezoidal_rule(y, dx=1.0) == 8.0

def test_simpsons_quadratic():
    # Integral of f(x)=x^2 from 0 to 2 is 8/3 ≈ 2.666667
    # Simpson's 1/3 rule is exact for quadratics
    y = np.array([0.0, 1.0, 4.0]) # 3 points (odd), dx=1
    assert pytest.approx(simpsons_rule(y, dx=1.0), abs=1e-10) == 8/3

def test_simpsons_even_points():
    # Simpson fallback to trapezoidal for last interval
    # f(x)=x, integral 0 to 3 is 4.5
    y = np.array([0.0, 1.0, 2.0, 3.0]) # 4 points (even)
    # Simpson on [0,2] (integral 2.0) + Trapezoid on [2,3] (integral 2.5) = 4.5
    assert pytest.approx(simpsons_rule(y, dx=1.0), abs=1e-10) == 4.5

def test_integration_zeros():
    y = np.zeros(10)
    assert trapezoidal_rule(y) == 0.0
    assert simpsons_rule(y) == 0.0

def test_integration_single_point():
    y = np.array([10.0])
    assert trapezoidal_rule(y) == 0.0
    assert simpsons_rule(y) == 0.0
