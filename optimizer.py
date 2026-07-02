from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np
import sympy as sp
from scipy.optimize import brentq, minimize_scalar


@dataclass(frozen=True)
class CriticalPoint:
    x: float
    y: float
    second_derivative: float
    classification: str
    source: str = "ponto crítico"


@dataclass(frozen=True)
class OptimizationResult:
    interval: tuple[float, float]
    first_derivative: sp.Expr
    second_derivative: sp.Expr
    critical_points: tuple[CriticalPoint, ...]
    global_max: CriticalPoint | None
    global_min: CriticalPoint | None
    flat_function: bool
    notes: tuple[str, ...]


def _to_float(value: object) -> float:
    arr = np.asarray(value)
    if arr.size == 0:
        return float("nan")
    return float(arr.reshape(-1)[0])


def _safe_eval(func: Callable, x: float) -> float:
    try:
        with np.errstate(all="ignore"):
            value = _to_float(func(float(x)))
    except (TypeError, ValueError, ZeroDivisionError, OverflowError):
        return float("nan")
    return value if np.isfinite(value) else float("nan")


def _deduplicate(values: list[float], tolerance: float = 1e-7) -> list[float]:
    result: list[float] = []
    for value in sorted(values):
        if not result or abs(value - result[-1]) > tolerance:
            result.append(value)
    return result


def _symbolic_polynomial_roots(
    derivative: sp.Expr,
    variable: sp.Symbol,
    lower: float,
    upper: float,
) -> list[float]:
    """Tenta obter todas as raízes reais do numerador quando ele é polinomial."""
    try:
        numerator, _ = sp.fraction(sp.together(derivative))
        polynomial = sp.Poly(numerator, variable)
    except (sp.PolynomialError, TypeError, ValueError):
        return []

    try:
        roots = polynomial.nroots(maxsteps=200)
    except Exception:
        # nroots pode falhar por não convergência em expressões mal condicionadas.
        return []

    result: list[float] = []
    for root in roots:
        root_complex = complex(root)
        if abs(root_complex.imag) <= 1e-8:
            root_real = float(root_complex.real)
            if lower - 1e-9 <= root_real <= upper + 1e-9:
                result.append(min(max(root_real, lower), upper))
    return result


def _numeric_roots(
    derivative_func: Callable,
    lower: float,
    upper: float,
    samples: int = 2500,
) -> list[float]:
    """Localiza raízes por mudança de sinal e também tangências próximas de zero."""
    xs = np.linspace(lower, upper, samples)
    with np.errstate(all="ignore"):
        try:
            ys = np.asarray(derivative_func(xs), dtype=float)
            if ys.ndim == 0:
                ys = np.full_like(xs, float(ys))
        except (TypeError, ValueError, ZeroDivisionError, OverflowError):
            ys = np.array([_safe_eval(derivative_func, x) for x in xs])

    roots: list[float] = []
    finite = np.isfinite(ys)
    scale = max(1.0, float(np.nanmax(np.abs(ys[finite]))) if finite.any() else 1.0)
    zero_tolerance = 1e-7 * scale

    for index in range(len(xs) - 1):
        x1, x2 = float(xs[index]), float(xs[index + 1])
        y1, y2 = ys[index], ys[index + 1]

        if not (np.isfinite(y1) and np.isfinite(y2)):
            continue
        if abs(y1) <= zero_tolerance:
            roots.append(x1)
        if y1 * y2 < 0:
            try:
                roots.append(
                    float(brentq(derivative_func, x1, x2, maxiter=200))
                )
            except (ValueError, RuntimeError, TypeError):
                pass

    if finite.any():
        # Captura raízes de multiplicidade par, que não trocam o sinal da derivada.
        abs_ys = np.where(finite, np.abs(ys), np.inf)
        candidate_indices = np.argsort(abs_ys)[: min(20, len(abs_ys))]
        dx = (upper - lower) / max(samples - 1, 1)
        for index in candidate_indices:
            if not np.isfinite(abs_ys[index]) or abs_ys[index] > max(zero_tolerance * 50, 1e-5):
                continue
            left = max(lower, float(xs[index] - 3 * dx))
            right = min(upper, float(xs[index] + 3 * dx))
            if right <= left:
                continue
            try:
                result = minimize_scalar(
                    lambda x: abs(_safe_eval(derivative_func, x)),
                    bounds=(left, right),
                    method="bounded",
                )
                if result.success and result.fun <= max(zero_tolerance * 10, 1e-6):
                    roots.append(float(result.x))
            except (ValueError, RuntimeError, TypeError):
                pass

    return roots


def _classify(
    x: float,
    function: Callable,
    second_derivative_func: Callable,
    lower: float,
    upper: float,
) -> tuple[float, str]:
    second_value = _safe_eval(second_derivative_func, x)
    tolerance = 1e-7
    if np.isfinite(second_value):
        if second_value > tolerance:
            return second_value, "mínimo local"
        if second_value < -tolerance:
            return second_value, "máximo local"

    # Caso o teste da segunda derivada seja inconclusivo, compara vizinhos.
    radius = max((upper - lower) * 1e-4, 1e-7)
    left_x = max(lower, x - radius)
    right_x = min(upper, x + radius)
    y = _safe_eval(function, x)
    left_y = _safe_eval(function, left_x)
    right_y = _safe_eval(function, right_x)

    if all(np.isfinite(value) for value in (y, left_y, right_y)):
        if y <= left_y and y <= right_y and (y < left_y or y < right_y):
            return second_value, "mínimo local (comparação numérica)"
        if y >= left_y and y >= right_y and (y > left_y or y > right_y):
            return second_value, "máximo local (comparação numérica)"

    return second_value, "teste inconclusivo"


def analyze_univariate(
    expression: sp.Expr,
    variable: sp.Symbol,
    lower: float,
    upper: float,
) -> OptimizationResult:
    """
    Analisa uma função de uma variável em intervalo fechado.

    A primeira e a segunda derivadas são simbólicas. As raízes podem ser obtidas
    simbolicamente (quando o numerador é polinomial) e numericamente. Os extremos
    globais são escolhidos entre pontos críticos e fronteiras válidas.
    """
    if not np.isfinite(lower) or not np.isfinite(upper) or lower >= upper:
        raise ValueError("O intervalo deve ter limites finitos e mínimo menor que máximo.")

    first = sp.simplify(sp.diff(expression, variable))
    second = sp.simplify(sp.diff(first, variable))

    function = sp.lambdify(variable, expression, modules=["numpy"])
    first_func = sp.lambdify(variable, first, modules=["numpy"])
    second_func = sp.lambdify(variable, second, modules=["numpy"])

    notes: list[str] = []

    # Derivada identicamente zero: função constante no intervalo.
    if sp.simplify(first) == 0:
        y = _safe_eval(function, lower)
        point = CriticalPoint(
            x=lower,
            y=y,
            second_derivative=0.0,
            classification="função constante",
            source="todo o intervalo",
        )
        return OptimizationResult(
            interval=(lower, upper),
            first_derivative=first,
            second_derivative=second,
            critical_points=(point,),
            global_max=point,
            global_min=point,
            flat_function=True,
            notes=("A derivada é zero em todo o intervalo; todos os pontos têm o mesmo valor.",),
        )

    roots = _symbolic_polynomial_roots(first, variable, lower, upper)
    roots.extend(_numeric_roots(first_func, lower, upper))
    roots = _deduplicate(
        [x for x in roots if lower + 1e-9 < x < upper - 1e-9],
        tolerance=max((upper - lower) * 1e-6, 1e-8),
    )

    critical_points: list[CriticalPoint] = []
    for root in roots:
        y = _safe_eval(function, root)
        if not np.isfinite(y):
            continue
        second_value, classification = _classify(
            root, function, second_func, lower, upper
        )
        critical_points.append(
            CriticalPoint(
                x=root,
                y=y,
                second_derivative=second_value,
                classification=classification,
            )
        )

    candidates: list[CriticalPoint] = list(critical_points)
    for x, source in ((lower, "fronteira inferior"), (upper, "fronteira superior")):
        y = _safe_eval(function, x)
        if np.isfinite(y):
            candidates.append(
                CriticalPoint(
                    x=x,
                    y=y,
                    second_derivative=_safe_eval(second_func, x),
                    classification="extremo de fronteira",
                    source=source,
                )
            )
        else:
            notes.append(f"A função não pôde ser avaliada na {source} ({x:.6g}).")

    if not candidates:
        return OptimizationResult(
            interval=(lower, upper),
            first_derivative=first,
            second_derivative=second,
            critical_points=tuple(critical_points),
            global_max=None,
            global_min=None,
            flat_function=False,
            notes=tuple(notes + ["Nenhum ponto válido foi encontrado no intervalo."]),
        )

    global_max = max(candidates, key=lambda point: point.y)
    global_min = min(candidates, key=lambda point: point.y)

    if not critical_points:
        notes.append(
            "Não há ponto crítico interno no intervalo; os extremos globais ocorrem nas fronteiras."
        )

    return OptimizationResult(
        interval=(lower, upper),
        first_derivative=first,
        second_derivative=second,
        critical_points=tuple(critical_points),
        global_max=global_max,
        global_min=global_min,
        flat_function=False,
        notes=tuple(notes),
    )
