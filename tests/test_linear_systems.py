import pytest
import numpy as np
from src.numerical_methods import gaussian_elimination, lu_decomposition, lu_solve

def test_gaussian_simple():
    # 2x + y = 5
    # x + 3y = 10
    # Solution: x=1, y=3
    A = np.array([[2, 1], [1, 3]])
    b = np.array([5, 10])
    x = gaussian_elimination(A, b)
    assert np.allclose(x, [1.0, 3.0], atol=1e-10)

def test_gaussian_three_vars():
    # x + y + z = 6
    # 2y + 5z = -4
    # 2x + 5y - z = 27
    # Solution: [5, 3, -2]
    A = np.array([[1, 1, 1], [0, 2, 5], [2, 5, -1]])
    b = np.array([6, -4, 27])
    x = gaussian_elimination(A, b)
    assert np.allclose(x, [5.0, 3.0, -2.0], atol=1e-10)

def test_lu_decomposition_simple():
    A = np.array([[2, 1], [1, 3]])
    L, U, P = lu_decomposition(A)
    # Check A = P.T @ L @ U
    assert np.allclose(P.T @ L @ U, A, atol=1e-10)
    # Check L is lower triangular with ones on diagonal
    assert np.allclose(L, np.tril(L))
    assert np.allclose(np.diag(L), np.ones(2))
    # Check U is upper triangular
    assert np.allclose(U, np.triu(U))

def test_lu_solve():
    A = np.array([[2, 1], [1, 3]])
    b = np.array([5, 10])
    L, U, P = lu_decomposition(A)
    x = lu_solve(L, U, P, b)
    assert np.allclose(x, [1.0, 3.0], atol=1e-10)

def test_lu_vs_gaussian():
    A = np.random.rand(5, 5)
    b = np.random.rand(5)
    
    x_gauss = gaussian_elimination(A, b)
    L, U, P = lu_decomposition(A)
    x_lu = lu_solve(L, U, P, b)
    
    assert np.allclose(x_gauss, x_lu, atol=1e-10)

def test_singular_matrix():
    A = np.array([[1, 2], [2, 4]]) # Singular
    b = np.array([1, 2])
    with pytest.raises(ValueError):
        gaussian_elimination(A, b)
    with pytest.raises(ValueError):
        lu_decomposition(A)
