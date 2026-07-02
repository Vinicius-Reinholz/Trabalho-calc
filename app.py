from __future__ import annotations

import math
import numpy as np
import plotly.graph_objects as go
import streamlit as st
import sympy as sp

from models import (
    SCENARIOS,
    VARIABLES,
    ads_per_hour,
    gamma,
    make_numeric_function,
    minutes_between_ads,
    substitute_frozen_values,
)
from optimizer import CriticalPoint, OptimizationResult, analyze_univariate

# Símbolo "x" para exibição (internamente o motor usa gamma, mas na tela mostramos x)
x_display = sp.Symbol("x")

def display_latex(expr):
    """Troca gamma por x na expressão para exibir com notação simples."""
    return sp.latex(expr.subs(gamma, x_display))

# ─── Configuração da página ──────────────────────────────────────────────────
st.set_page_config(
    page_title="Otimização de Lucro — Cálculo I",
    page_icon="📐",
    layout="centered",
)

# ─── Estilos CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.step-header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 0.8rem 1.2rem;
    border-radius: 10px;
    color: white;
    font-size: 1.15rem;
    font-weight: 700;
    margin: 1.5rem 0 0.8rem 0;
}
.info-card {
    background: rgba(102, 126, 234, 0.08);
    border: 1px solid rgba(102, 126, 234, 0.25);
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin: 0.5rem 0;
    line-height: 1.7;
}
.result-card {
    background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
    border-radius: 10px;
    padding: 1.2rem 1.5rem;
    color: #111;
    font-weight: 600;
    margin: 1rem 0;
    text-align: center;
    font-size: 1.05rem;
}
.math-highlight {
    background: rgba(233, 69, 96, 0.08);
    border-left: 4px solid #e94560;
    border-radius: 0 8px 8px 0;
    padding: 0.8rem 1.2rem;
    margin: 0.5rem 0;
    line-height: 1.7;
}
.comparison-card {
    background: rgba(255, 165, 0, 0.08);
    border: 1px solid rgba(255, 165, 0, 0.25);
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin: 0.5rem 0;
    line-height: 1.7;
}
</style>
""", unsafe_allow_html=True)


# ─── Funções auxiliares ──────────────────────────────────────────────────────
def safe_eval(expression, variable, x_val):
    fn = make_numeric_function(expression, variable)
    try:
        with np.errstate(all="ignore"):
            v = np.asarray(fn(float(x_val)), dtype=float)
        if v.size == 0:
            return float("nan")
        r = float(v.reshape(-1)[0])
    except (TypeError, ValueError, ZeroDivisionError, OverflowError):
        return float("nan")
    return r if np.isfinite(r) else float("nan")


def sample(expr, var, lo, hi, n=600):
    xs = np.linspace(lo, hi, n)
    fn = make_numeric_function(expr, var)
    try:
        with np.errstate(all="ignore"):
            ys = np.asarray(fn(xs), dtype=float)
        if ys.ndim == 0:
            ys = np.full_like(xs, float(ys))
    except (TypeError, ValueError, ZeroDivisionError, OverflowError):
        ys = np.array([safe_eval(expr, var, x) for x in xs])
    ys[~np.isfinite(ys)] = np.nan
    return xs, ys


# ─── Funções de gráfico ─────────────────────────────────────────────────────

def grafico_funcao_lucro(expr, var, result, x_usuario):
    """Gráfico 1: Curva de lucro L(x) com ponto do usuário e máximo."""
    lo, hi = result.interval
    xs, ys = sample(expr, var, lo, hi)

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=xs, y=ys,
        mode="lines",
        fill="tozeroy",
        fillcolor="rgba(102, 126, 234, 0.12)",
        line=dict(color="#667eea", width=3),
        name="L(x) — Lucro",
        hovertemplate="x = %{x:.3f}<br>L(x) = %{y:.4f}<extra></extra>",
    ))

    if result.global_max:
        mx, my = result.global_max.x, result.global_max.y
        fig.add_trace(go.Scatter(
            x=[mx], y=[my],
            mode="markers",
            marker=dict(size=16, color="#38ef7d", symbol="star",
                        line=dict(color="white", width=2)),
            name=f"Máximo: x*={mx:.3f}",
            hovertemplate=f"<b>MÁXIMO</b><br>x* = {mx:.4f}<br>L = {my:.4f}<extra></extra>",
        ))
        fig.add_annotation(
            x=mx, y=my,
            text=f"★ Lucro Máximo<br>x* = {mx:.3f}<br>L(x*) = {my:.4f}",
            showarrow=True, arrowhead=2, arrowcolor="#38ef7d", arrowwidth=2,
            ax=60, ay=-50,
            font=dict(size=11, color="#38ef7d"),
            bgcolor="rgba(20,20,30,0.9)", bordercolor="#38ef7d", borderpad=6,
        )

    lucro_usuario = safe_eval(expr, var, x_usuario)
    if np.isfinite(lucro_usuario):
        fig.add_trace(go.Scatter(
            x=[x_usuario], y=[lucro_usuario],
            mode="markers",
            marker=dict(size=14, color="#ff6b6b", symbol="circle",
                        line=dict(color="white", width=2)),
            name=f"Sua escolha: x={x_usuario:.2f}",
            hovertemplate=f"<b>Sua escolha</b><br>x = {x_usuario:.2f}<br>L(x) = {lucro_usuario:.4f}<extra></extra>",
        ))
        fig.add_annotation(
            x=x_usuario, y=lucro_usuario,
            text=f"Sua escolha<br>x = {x_usuario:.2f}",
            showarrow=True, arrowhead=2, arrowcolor="#ff6b6b", arrowwidth=1.5,
            ax=-55, ay=40,
            font=dict(size=10, color="#ff6b6b"),
            bgcolor="rgba(20,20,30,0.9)", bordercolor="#ff6b6b", borderpad=4,
        )

    fig.update_layout(
        title=dict(text="Curva de Lucro L(x)", font=dict(size=16)),
        xaxis_title="x — Intensidade de Anúncios",
        yaxis_title="L(x) — Lucro",
        height=400,
        hovermode="x unified",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(18,18,28,0.6)",
        font=dict(color="#ccc"),
        margin=dict(l=10, r=10, t=50, b=10),
    )
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.06)")
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.06)")
    return fig


def grafico_primeira_derivada(deriv_expr, var, result):
    """Gráfico 2: L'(x) com regiões coloridas e ponto crítico."""
    lo, hi = result.interval
    xs, ys = sample(deriv_expr, var, lo, hi)

    fig = go.Figure()

    ys_pos = np.where(ys >= 0, ys, 0)
    ys_neg = np.where(ys <= 0, ys, 0)

    fig.add_trace(go.Scatter(
        x=xs, y=ys_pos,
        fill="tozeroy",
        fillcolor="rgba(56, 239, 125, 0.25)",
        line=dict(width=0),
        name="Região: lucro crescendo ↑",
        hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter(
        x=xs, y=ys_neg,
        fill="tozeroy",
        fillcolor="rgba(233, 69, 96, 0.25)",
        line=dict(width=0),
        name="Região: lucro caindo ↓",
        hoverinfo="skip",
    ))

    fig.add_trace(go.Scatter(
        x=xs, y=ys,
        mode="lines",
        line=dict(color="#ff9f43", width=3),
        name="L'(x) — primeira derivada",
        hovertemplate="x = %{x:.3f}<br>L'(x) = %{y:.4f}<extra></extra>",
    ))

    fig.add_hline(y=0, line_dash="solid", line_color="rgba(255,255,255,0.4)", line_width=1.5)

    for pt in result.critical_points:
        fig.add_trace(go.Scatter(
            x=[pt.x], y=[0],
            mode="markers",
            marker=dict(size=15, color="#e94560", symbol="circle",
                        line=dict(color="white", width=2.5)),
            name=f"Ponto Crítico: x = {pt.x:.3f}",
            hovertemplate=f"<b>PONTO CRÍTICO</b><br>x = {pt.x:.4f}<br>L'(x) = 0<extra></extra>",
        ))
        fig.add_annotation(
            x=pt.x, y=0,
            text=f"<b>L'(x) = 0</b><br>x = {pt.x:.3f}<br>Ponto Crítico!",
            showarrow=True, arrowhead=2, arrowcolor="#e94560", arrowwidth=2,
            ax=70, ay=-50,
            font=dict(size=11, color="#e94560"),
            bgcolor="rgba(20,20,30,0.9)", bordercolor="#e94560", borderpad=6,
        )

    xs_finite = xs[np.isfinite(ys)]
    ys_finite = ys[np.isfinite(ys)]
    if len(xs_finite) > 20:
        mask_pos = ys_finite > 0.05 * max(abs(ys_finite.min()), abs(ys_finite.max()))
        if mask_pos.any():
            idx = np.where(mask_pos)[0][len(np.where(mask_pos)[0])//3]
            fig.add_annotation(
                x=float(xs_finite[idx]), y=float(ys_finite[idx] * 0.6),
                text="↑ Lucro CRESCENDO<br>(L'(x) > 0)",
                showarrow=False,
                font=dict(size=11, color="#38ef7d"),
            )
        mask_neg = ys_finite < -0.05 * max(abs(ys_finite.min()), abs(ys_finite.max()))
        if mask_neg.any():
            idx = np.where(mask_neg)[0][len(np.where(mask_neg)[0])//3]
            fig.add_annotation(
                x=float(xs_finite[idx]), y=float(ys_finite[idx] * 0.6),
                text="↓ Lucro CAINDO<br>(L'(x) < 0)",
                showarrow=False,
                font=dict(size=11, color="#e94560"),
            )

    fig.update_layout(
        title=dict(text="Primeira Derivada L'(x) — Taxa de variação do lucro", font=dict(size=16)),
        xaxis_title="x — Intensidade de Anúncios",
        yaxis_title="L'(x)",
        height=380,
        hovermode="x unified",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(18,18,28,0.6)",
        font=dict(color="#ccc"),
        margin=dict(l=10, r=10, t=50, b=10),
    )
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.06)")
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.06)")
    return fig


def grafico_segunda_derivada(second_expr, var, result):
    """Gráfico 3: L''(x) com destaque no ponto crítico."""
    lo, hi = result.interval
    xs, ys = sample(second_expr, var, lo, hi)

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=xs, y=ys,
        mode="lines",
        line=dict(color="#a29bfe", width=3),
        name="L''(x) — segunda derivada",
        hovertemplate="x = %{x:.3f}<br>L''(x) = %{y:.4f}<extra></extra>",
    ))

    fig.add_hline(y=0, line_dash="dash", line_color="rgba(255,255,255,0.3)", line_width=1)

    for pt in result.critical_points:
        d2_val = pt.second_derivative
        if np.isfinite(d2_val):
            cor = "#38ef7d" if d2_val < 0 else "#e94560"
            tipo = "MÁXIMO ✓" if d2_val < 0 else "MÍNIMO"
            fig.add_trace(go.Scatter(
                x=[pt.x], y=[d2_val],
                mode="markers",
                marker=dict(size=14, color=cor, symbol="diamond",
                            line=dict(color="white", width=2)),
                name=f"L''({pt.x:.3f}) = {d2_val:.3f}",
                hovertemplate=(
                    f"<b>Teste da 2ª Derivada</b><br>"
                    f"x = {pt.x:.4f}<br>"
                    f"L''(x) = {d2_val:.4f}<br>"
                    f"Resultado: {tipo}<extra></extra>"
                ),
            ))
            fig.add_annotation(
                x=pt.x, y=d2_val,
                text=f"<b>L''(x*) = {d2_val:.3f}</b><br>{'< 0 → ' + tipo}",
                showarrow=True, arrowhead=2, arrowcolor=cor, arrowwidth=2,
                ax=-70, ay=-45,
                font=dict(size=11, color=cor),
                bgcolor="rgba(20,20,30,0.9)", bordercolor=cor, borderpad=6,
            )

    fig.update_layout(
        title=dict(text="Segunda Derivada L''(x) — Teste de concavidade", font=dict(size=16)),
        xaxis_title="x — Intensidade de Anúncios",
        yaxis_title="L''(x)",
        height=340,
        hovermode="x unified",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(18,18,28,0.6)",
        font=dict(color="#ccc"),
        margin=dict(l=10, r=10, t=50, b=10),
    )
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.06)")
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.06)")
    return fig


# ══════════════════════════════════════════════════════════════════════════════
# APRESENTAÇÃO
# ══════════════════════════════════════════════════════════════════════════════

st.title("📐 Otimização de Lucro e Custo utilizando Derivadas")
st.markdown("**Cálculo I** — Aplicação prática no mercado de aplicativos móveis")
st.divider()

# ─── Contextualização ────────────────────────────────────────────────────────
st.markdown('<div class="step-header">📱 Contextualização: O Problema Real</div>', unsafe_allow_html=True)

st.markdown("""
O jogo de celular **Doom & Destiny** usa duas estratégias para ganhar dinheiro:

| Versão | Descrição | Receita |
|--------|-----------|---------|
| **Gratuita** | Jogador não paga, mas vê anúncios | Publicidade |
| **Paga** | Jogador paga e não vê anúncios | Venda direta |

A pergunta que todo desenvolvedor precisa responder é:
""")

st.markdown("""
<div class="info-card">
<b>❓ Pergunta central:</b> Qual é a intensidade ideal de anúncios que <b>maximiza o lucro total</b>?<br><br>
• Poucos anúncios → pouca receita de publicidade<br>
• Muitos anúncios → jogadores abandonam o jogo<br>
• <b>Existe um ponto de equilíbrio — e o Cálculo nos diz exatamente onde ele está!</b>
</div>
""", unsafe_allow_html=True)

# ─── Parâmetros avançados ─────────────────────────────────────────────────────
with st.expander("⚙️ Parâmetros do modelo (clique para ajustar)", expanded=False):
    st.caption("Constantes que representam características do mercado. Para a apresentação, use os valores padrão.")
    scenario_name = st.selectbox("Cenário:", options=list(SCENARIOS.keys()), index=0)
    c1, c2 = st.columns(2)
    p_val = c1.slider("Preço da versão paga (p)", 0.01, 1.0, float(VARIABLES["p"].default))
    k_val = c2.slider("Receita por anúncio (k)", 0.01, 1.0, float(VARIABLES["k"].default))
    e_val = c1.slider("Incerteza do usuário (ε)", 0.01, 1.0, float(VARIABLES["epsilon"].default))
    d_val = c2.slider("Fator de retenção (δ)", 0.01, 1.0, float(VARIABLES["delta"].default))
    values = {"p": p_val, "k": k_val, "epsilon": e_val, "delta": d_val}
    scenario_expression = SCENARIOS[scenario_name]

univariate = substitute_frozen_values(scenario_expression, "gamma", values)

# Executar otimizador
try:
    result = analyze_univariate(univariate, gamma, 0.01, 1.00)
except Exception as exc:
    st.error(f"Erro no cálculo: {exc}")
    st.stop()


# ═══════════════════════════════════════════════════════════════════════════════
# PASSO 1: A FUNÇÃO DE LUCRO
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="step-header">📊 Passo 1 — Modelar o lucro como uma função L(x)</div>', unsafe_allow_html=True)

st.markdown(r"""
Para aplicar Cálculo, o primeiro passo é expressar o lucro como uma **função matemática**.
Chamamos:
- $L$ = **Lucro** total do desenvolvedor  
- $x$ = **Intensidade de anúncios** (de 0 a 1)

Após fixar os parâmetros do mercado, a função de lucro fica:
""")

st.latex(r"L(x) = " + display_latex(univariate))

st.markdown("""
<div class="info-card">
<b>O que é x (intensidade de anúncios)?</b><br>
É um número entre 0 e 1:<br>
• x = 0 → nenhum anúncio (zero receita de publicidade)<br>
• x = 0.33 → intensidade moderada (ex: 1 anúncio a cada 3 min)<br>
• x = 1 → saturação total (jogador desiste)
</div>
""", unsafe_allow_html=True)

st.markdown("**Explore a curva:** arraste o controle abaixo e tente adivinhar onde o lucro é máximo.")

current_x = st.slider(
    "Intensidade de anúncios (x):",
    min_value=0.01, max_value=1.00, value=0.15, step=0.01,
    help="Arraste para ver como o lucro muda. A estrela ★ mostra o máximo real calculado pela derivada.",
)

st.plotly_chart(
    grafico_funcao_lucro(univariate, gamma, result, current_x),
    use_container_width=True,
)

if result.global_max:
    lucro_usr = safe_eval(univariate, gamma, current_x)
    pct = (lucro_usr / result.global_max.y * 100) if result.global_max.y != 0 else 0
    if pct >= 98:
        st.success(f"Excelente! Com x = {current_x:.2f} você atinge **{pct:.1f}%** do lucro máximo.")
    elif pct >= 85:
        st.info(f"Bom chute! Com x = {current_x:.2f} você atinge **{pct:.1f}%** do lucro máximo. Mas a derivada pode encontrar o ponto exato.")
    else:
        st.warning(f"Com x = {current_x:.2f} você atinge apenas **{pct:.1f}%** do lucro máximo. Será que o Cálculo consegue achar o topo exato?")


# ═══════════════════════════════════════════════════════════════════════════════
# PASSO 2: PRIMEIRA DERIVADA
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="step-header">📉 Passo 2 — Calcular a Primeira Derivada e encontrar pontos críticos</div>', unsafe_allow_html=True)

st.markdown(r"""
Adivinhar no gráfico é impreciso. O **Cálculo Diferencial** nos dá um método exato:
a **Primeira Derivada** $L'(x)$.
""")

col_esq, col_dir = st.columns(2)

with col_esq:
    st.markdown("""
<div class="info-card">
<b>O que a Derivada mede?</b><br><br>
A derivada L'(x) indica a <b>taxa de variação</b> do lucro:<br><br>
• <span style="color:#38ef7d">L'(x) > 0</span> → lucro está <b>crescendo</b><br>
• <span style="color:#e94560">L'(x) < 0</span> → lucro está <b>diminuindo</b><br>
• <b>L'(x) = 0</b> → lucro parou de mudar → <b>ponto crítico!</b>
</div>
""", unsafe_allow_html=True)

with col_dir:
    st.markdown("""
<div class="math-highlight">
<b>Método para encontrar o máximo:</b><br><br>
1️⃣ Calcular a derivada L'(x)<br>
2️⃣ Igualar a zero: L'(x) = 0<br>
3️⃣ Resolver a equação para encontrar x*<br>
4️⃣ Verificar se é máximo (usando a 2ª derivada)
</div>
""", unsafe_allow_html=True)

st.markdown("**A derivada calculada simbolicamente é:**")
st.latex(r"L'(x) = \frac{dL}{dx} = " + display_latex(result.first_derivative))

st.markdown("""
No gráfico abaixo, observe que:
- A **região verde** mostra onde o lucro está crescendo (derivada positiva)
- A **região vermelha** mostra onde o lucro está caindo (derivada negativa)
- O **ponto vermelho** marca exatamente onde L'(x) = 0 — o **ponto crítico**
""")

st.plotly_chart(
    grafico_primeira_derivada(result.first_derivative, gamma, result),
    use_container_width=True,
)

if result.critical_points:
    pt = result.critical_points[0]
    st.markdown(f"""
<div class="math-highlight">
<b>Resultado:</b> Igualando L'(x) = 0, encontramos o ponto crítico em <b>x* = {pt.x:.4f}</b>.<br><br>
Isso significa que neste ponto o lucro para de crescer e começa a diminuir — é um <b>candidato a máximo</b>!<br>
Mas como temos certeza? Precisamos do <b>teste da segunda derivada</b>.
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PASSO 3: SEGUNDA DERIVADA
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="step-header">🔍 Passo 3 — Teste da Segunda Derivada: confirmar se é máximo ou mínimo</div>', unsafe_allow_html=True)

st.markdown(r"""
Encontrar $L'(x) = 0$ nos dá um **candidato**, mas pode ser máximo ou mínimo.
A **Segunda Derivada** $L''(x)$ resolve essa dúvida:
""")

st.markdown("""
<div class="info-card">
<b>Regra da Segunda Derivada:</b><br><br>
Seja x* um ponto onde L'(x*) = 0. Então:<br><br>
• Se <b>L''(x*) < 0</b> → a curva é <b>côncava para baixo</b> → é um <b>MÁXIMO</b> ✅<br>
• Se <b>L''(x*) > 0</b> → a curva é <b>côncava para cima</b> → é um <b>MÍNIMO</b> ❌<br>
• Se <b>L''(x*) = 0</b> → teste inconclusivo (precisa de análise adicional)
</div>
""", unsafe_allow_html=True)

st.markdown("**A segunda derivada calculada é:**")
st.latex(r"L''(x) = \frac{d^2L}{dx^2} = " + display_latex(result.second_derivative))

st.plotly_chart(
    grafico_segunda_derivada(result.second_derivative, gamma, result),
    use_container_width=True,
)

if result.critical_points:
    pt = result.critical_points[0]
    d2 = pt.second_derivative
    if np.isfinite(d2) and d2 < 0:
        st.markdown(f"""
<div class="math-highlight">
<b>Verificação:</b> No ponto crítico x* = {pt.x:.4f}:<br><br>
&nbsp;&nbsp;&nbsp;&nbsp;L''({pt.x:.4f}) = <b>{d2:.4f}</b><br><br>
Como L''(x*) = {d2:.4f} <b>< 0</b>, a curva é côncava para baixo nesse ponto.<br>
<b>Conclusão: x* = {pt.x:.4f} é um ponto de MÁXIMO.</b> ✅
</div>
""", unsafe_allow_html=True)
    elif np.isfinite(d2) and d2 > 0:
        st.markdown(f"""
<div class="math-highlight">
<b>Verificação:</b> L''({pt.x:.4f}) = {d2:.4f} > 0 → ponto de mínimo.
O máximo global ocorre nas fronteiras do intervalo.
</div>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# PASSO 4: CONCLUSÃO
# ═══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="step-header">🏆 Passo 4 — Resultado final e interpretação</div>', unsafe_allow_html=True)

if result.global_max:
    gm = result.global_max
    max_ads = 60.0
    ads_h = ads_per_hour(gm.x, max_ads)
    mins = minutes_between_ads(ads_h)

    st.markdown("**Resumo do processo de otimização:**")

    st.markdown(f"""
| Etapa | Operação | Resultado |
|-------|----------|-----------|
| **1.** Função | L(x) | Modelada a partir do cenário econômico |
| **2.** 1ª Derivada | L'(x) = 0 | Ponto crítico em **x* = {gm.x:.4f}** |
| **3.** 2ª Derivada | L''(x*) = {gm.second_derivative:.4f} | {"< 0 → **Máximo confirmado** ✅" if gm.second_derivative < 0 else "Máximo por fronteira"} |
| **4.** Lucro | L(x*) | **{gm.y:.4f}** (normalizado) |
""")

    st.markdown(f"""
<div class="result-card">
🏆 O LUCRO É MAXIMIZADO com x* = {gm.x:.4f}<br>
Isso equivale a <b>{ads_h:.1f} anúncios por hora</b> — ou seja, <b>1 anúncio a cada {mins:.1f} minutos</b>
</div>
""", unsafe_allow_html=True)

    st.markdown("#### Comparação com o jogo real:")

    gamma_dd = 1.0 / 3.0
    lucro_dd = safe_eval(univariate, gamma, gamma_dd)
    lucro_otimo = gm.y
    diff_pct = ((lucro_otimo - lucro_dd) / abs(lucro_dd) * 100) if lucro_dd != 0 else 0

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"""
<div class="comparison-card">
<b>Doom & Destiny (real)</b><br>
x = 0.333 (1 anúncio a cada 3 min)<br>
Lucro = {lucro_dd:.4f}
</div>
""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
<div class="result-card">
<b>Otimizado por Cálculo</b><br>
x* = {gm.x:.4f} (1 anúncio a cada {mins:.1f} min)<br>
Lucro = {lucro_otimo:.4f}
</div>
""", unsafe_allow_html=True)

    if diff_pct > 0:
        st.markdown(f"Com a otimização usando derivadas, o lucro seria **{diff_pct:.1f}% maior** do que a política original do jogo.")
    elif diff_pct < 0:
        st.markdown(f"A política do Doom & Destiny já está próxima do ótimo — apenas **{abs(diff_pct):.1f}%** acima do resultado calculado.")
    else:
        st.markdown("A política do Doom & Destiny coincide com o ótimo calculado!")

else:
    st.info("Com estes parâmetros a função é linear — o máximo ocorre numa das extremidades do intervalo.")

st.divider()
st.caption("Apresentação interativa — Cálculo I · Otimização de Problemas de Lucro e Custo utilizando Derivadas")
