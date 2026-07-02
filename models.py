from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np
import sympy as sp

# Símbolos do modelo do artigo.
p, gamma, k, epsilon, delta = sp.symbols(
    "p gamma k epsilon delta", real=True
)

# Equação (4): cenário em que a publicidade é a principal fonte de receita.
PROFIT_AD_BASED = sp.simplify(
    p * (1 - p / (gamma * (1 + delta)))
    + k * gamma * (p / (gamma * (1 + delta)) - epsilon / 2)
    - gamma**2
)

# Equação (5): cenário em que a versão paga é a principal fonte de receita.
PROFIT_PAY_BASED = sp.simplify(
    p * (1 - p / (2 * gamma))
    + (p / 2) * (p / (2 * gamma) - p / (delta * gamma) + epsilon)
    + k * gamma * (p / (2 * gamma))
    + (k * gamma / 2) * (p / (delta * gamma) - epsilon)
    - gamma**2
)


@dataclass(frozen=True)
class VariableSpec:
    key: str
    symbol: sp.Symbol
    label: str
    short_label: str
    description: str
    domain_min: float
    domain_max: float
    default: float
    step: float


VARIABLES: dict[str, VariableSpec] = {
    "gamma": VariableSpec(
        key="gamma",
        symbol=gamma,
        label="Intensidade dos anúncios (γ)",
        short_label="γ",
        description=(
            "Nível normalizado de publicidade. Quanto maior γ, maior a exposição "
            "a anúncios e menor a utilidade da versão gratuita."
        ),
        domain_min=0.01,
        domain_max=1.0,
        default=1 / 3,
        step=0.01,
    ),
    "p": VariableSpec(
        key="p",
        symbol=p,
        label="Preço normalizado da versão paga (p)",
        short_label="p",
        description=(
            "Preço da versão sem anúncios em escala normalizada, conforme o modelo acadêmico."
        ),
        domain_min=0.001,
        domain_max=1.0,
        default=0.30,
        step=0.01,
    ),
    "k": VariableSpec(
        key="k",
        symbol=k,
        label="Efetividade financeira dos anúncios (k)",
        short_label="k",
        description=(
            "Pagamento obtido pelo desenvolvedor por unidade de intensidade publicitária."
        ),
        domain_min=0.0,
        domain_max=1.0,
        default=0.56,
        step=0.01,
    ),
    "epsilon": VariableSpec(
        key="epsilon",
        symbol=epsilon,
        label="Incerteza sobre a utilidade do aplicativo (ε)",
        short_label="ε",
        description=(
            "Incerteza inicial do usuário sobre o quanto irá gostar do aplicativo."
        ),
        domain_min=0.0,
        domain_max=1.0,
        default=0.40,
        step=0.01,
    ),
    "delta": VariableSpec(
        key="delta",
        symbol=delta,
        label="Persistência/retenção (δ)",
        short_label="δ",
        description=(
            "Parcela da utilidade que permanece no segundo período. Maior δ indica menor saciação."
        ),
        domain_min=0.01,
        domain_max=1.0,
        default=0.53,
        step=0.01,
    ),
}

SCENARIOS = {
    "Baseado em anúncios — Equação (4)": PROFIT_AD_BASED,
    "Baseado na versão paga — Equação (5)": PROFIT_PAY_BASED,
}


def expression_for_scenario(scenario_name: str) -> sp.Expr:
    """Retorna a expressão simbólica de lucro do cenário selecionado."""
    try:
        return SCENARIOS[scenario_name]
    except KeyError as exc:
        raise ValueError(f"Cenário desconhecido: {scenario_name}") from exc


def substitute_frozen_values(
    expression: sp.Expr,
    selected_key: str,
    values: dict[str, float],
) -> sp.Expr:
    """Congela todos os parâmetros, exceto a variável escolhida."""
    substitutions = {
        spec.symbol: float(values[key])
        for key, spec in VARIABLES.items()
        if key != selected_key
    }
    return sp.simplify(expression.subs(substitutions))


def make_numeric_function(expression: sp.Expr, variable: sp.Symbol) -> Callable:
    """Converte expressão SymPy em função NumPy vetorizada."""
    return sp.lambdify(variable, expression, modules=["numpy"])


def experience_from_gamma(gamma_value: float | np.ndarray) -> float | np.ndarray:
    """Experiência simplificada da versão gratuita: E(γ) = 1 - γ."""
    return 1.0 - np.asarray(gamma_value)


def ads_per_hour(gamma_value: float, max_ads_per_hour: float) -> float:
    """Conversão didática de intensidade normalizada para anúncios por hora."""
    return float(gamma_value) * float(max_ads_per_hour)


def minutes_between_ads(ad_count_per_hour: float) -> float:
    """Minutos entre anúncios; infinito quando não há anúncios."""
    if ad_count_per_hour <= 0:
        return float("inf")
    return 60.0 / float(ad_count_per_hour)


def scenario_validity(
    scenario_name: str,
    p_value: float,
    gamma_value: float,
    epsilon_value: float,
    delta_value: float,
) -> tuple[bool, list[str]]:
    """
    Faz uma checagem didática das condições de segmentação usadas na derivação.

    A função não substitui a análise completa de equilíbrio do artigo. Ela apenas
    evita interpretar a fórmula fora de algumas condições básicas dos segmentos.
    """
    messages: list[str] = []

    if gamma_value <= 0:
        return False, ["γ precisa ser maior que zero, pois aparece no denominador."]
    if delta_value <= 0 and "paga" in scenario_name.lower():
        return False, ["δ precisa ser maior que zero no cenário baseado na versão paga."]

    if "anúncios" in scenario_name.lower():
        boundary = p_value / (gamma_value * (1 + delta_value))
        if boundary < epsilon_value:
            messages.append(
                "A condição ε ≤ p/[γ(1+δ)] não é satisfeita para os segmentos da Equação (4)."
            )
        if boundary > 1:
            messages.append(
                "A condição p/[γ(1+δ)] ≤ 1 não é satisfeita; isso corresponde a um caso especial do artigo."
            )
    else:
        threshold_paid = p_value / (2 * gamma_value)
        threshold_switch = p_value / (delta_value * gamma_value) - epsilon_value
        if threshold_paid > epsilon_value:
            messages.append(
                "A condição p/(2γ) ≤ ε não é satisfeita para a segmentação principal da Equação (5)."
            )
        if threshold_switch < 0:
            messages.append(
                "O limite p/(δγ) − ε ficou negativo, indicando outra configuração de segmentos."
            )
        if threshold_switch > threshold_paid:
            messages.append(
                "O segmento de usuários que migram da versão gratuita para a paga não existe neste ponto."
            )

    return len(messages) == 0, messages
