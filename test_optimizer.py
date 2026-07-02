import math

from models import PROFIT_AD_BASED, VARIABLES, substitute_frozen_values
from optimizer import analyze_univariate


def test_gamma_optimization_returns_finite_extrema():
    values = {
        "p": 0.30,
        "gamma": 1 / 3,
        "k": 0.56,
        "epsilon": 0.40,
        "delta": 0.53,
    }
    expression = substitute_frozen_values(PROFIT_AD_BASED, "gamma", values)
    result = analyze_univariate(expression, VARIABLES["gamma"].symbol, 0.05, 0.95)
    assert result.global_max is not None
    assert result.global_min is not None
    assert math.isfinite(result.global_max.y)
    assert math.isfinite(result.global_min.y)


def test_linear_parameter_uses_boundaries():
    values = {
        "p": 0.30,
        "gamma": 1 / 3,
        "k": 0.56,
        "epsilon": 0.40,
        "delta": 0.53,
    }
    expression = substitute_frozen_values(PROFIT_AD_BASED, "k", values)
    result = analyze_univariate(expression, VARIABLES["k"].symbol, 0.0, 1.0)
    assert result.global_max is not None
    assert result.global_min is not None
    assert not result.critical_points
