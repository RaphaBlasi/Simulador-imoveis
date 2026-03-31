"""
PortfolioRE Analytics
Ferramenta de Análise de Viabilidade Financeira de Portfólio Imobiliário
Autor: gerado para análise quantitativa de real estate
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Any
from itertools import product as iproduct
import copy
import io

# ── numpy_financial com fallback ─────────────────────────────────────────────
try:
    import numpy_financial as npf
    HAS_NPF = True
except ImportError:
    HAS_NPF = False

# ════════════════════════════════════════════════════════════════════════════════
# PAGE CONFIG
# ════════════════════════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="PortfolioRE Analytics",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ════════════════════════════════════════════════════════════════════════════════
# GLOBAL CSS — Dark Financial Dashboard
# ════════════════════════════════════════════════════════════════════════════════

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=IBM+Plex+Sans:wght@300;400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap');

:root{
  --bg:#090d14; --surf:#101520; --surf2:#18202e; --surf3:#1e2840;
  --bdr:#253048; --bdr2:#354060;
  --gold:#c9922a; --gold2:#e8b84b; --gold3:#f5d080;
  --text:#ccd9f0; --muted:#607090; --muted2:#8090b0;
  --green:#27ae60; --green2:#2ecc71;
  --red:#c0392b; --red2:#e74c3c;
  --blue:#2980b9; --blue2:#3498db;
  --radius:8px;
}

/* ── App shell ─────────────────────────────── */
.stApp{background:var(--bg);color:var(--text);font-family:'IBM Plex Sans',sans-serif;}
.block-container{padding-top:1rem;}

/* ── Typography ─────────────────────────────── */
h1,h2,h3{font-family:'Playfair Display',serif;letter-spacing:-0.5px;}
h1{color:var(--gold2);font-size:2.4rem;}
h2{color:var(--gold);font-size:1.6rem;}
h3{color:var(--gold);font-size:1.2rem;margin:1.2rem 0 .6rem;}

/* ── Metric cards ────────────────────────────── */
.kpi-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin:12px 0;}
.kpi-card{
  background:var(--surf);border:1px solid var(--bdr);
  border-top:3px solid var(--gold);border-radius:var(--radius);
  padding:14px 16px;text-align:center;
}
.kpi-val{font-family:'IBM Plex Mono',monospace;font-size:1.15rem;font-weight:600;color:var(--text);}
.kpi-lbl{font-size:.68rem;color:var(--muted);text-transform:uppercase;letter-spacing:.9px;margin-top:5px;}

/* ── Section headers ─────────────────────────── */
.sec-hdr{
  font-family:'Playfair Display',serif;font-size:1rem;color:var(--gold);
  border-bottom:1px solid var(--bdr2);padding-bottom:6px;margin:22px 0 12px;
}

/* ── Alerts ──────────────────────────────────── */
.alert{border-radius:var(--radius);padding:10px 14px;font-size:.82rem;margin:8px 0;}
.alert-red{background:rgba(199,57,43,.12);border:1px solid var(--red2);color:#f1948a;}
.alert-green{background:rgba(39,174,96,.12);border:1px solid var(--green2);color:#82e0aa;}
.alert-gold{background:rgba(201,146,42,.12);border:1px solid var(--gold);color:var(--gold2);}
.alert-blue{background:rgba(41,128,185,.12);border:1px solid var(--blue2);color:#85c1e9;}

/* ── Verdict cards ───────────────────────────── */
.verdict-card{
  background:var(--surf2);border:1px solid var(--bdr2);border-radius:var(--radius);
  padding:14px;text-align:center;
}
.verdict-prop{font-size:.72rem;color:var(--muted);text-transform:uppercase;letter-spacing:.8px;}
.verdict-pay{font-size:.9rem;color:var(--gold2);font-weight:600;margin:6px 0 4px;}
.verdict-rent{font-size:.85rem;color:var(--blue2);}
.verdict-sub{font-size:.72rem;color:var(--muted2);margin-top:6px;}

/* ── Tabs ────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"]{
  background:var(--surf);border-radius:6px;padding:3px;
  border:1px solid var(--bdr);gap:2px;
}
.stTabs [data-baseweb="tab"]{
  color:var(--muted2);font-family:'IBM Plex Sans',sans-serif;font-size:.85rem;
  border-radius:4px;padding:6px 14px;
}
.stTabs [aria-selected="true"]{
  background:var(--surf3) !important;color:var(--gold2) !important;font-weight:600;
}
.stTabs [data-baseweb="tab-panel"]{padding-top:1rem;}

/* ── Inputs ──────────────────────────────────── */
div[data-testid="stNumberInput"] input,
div[data-testid="stTextInput"] input{
  background:var(--surf2) !important;color:var(--text) !important;
  border-color:var(--bdr2) !important;font-family:'IBM Plex Mono',monospace;font-size:.85rem;
}
div[data-testid="stSelectbox"] > div{
  background:var(--surf2) !important;color:var(--text) !important;border-color:var(--bdr2) !important;
}
label{color:var(--muted2) !important;font-size:.78rem !important;}

/* ── Divider ─────────────────────────────────── */
hr{border-color:var(--bdr) !important;margin:1.2rem 0;}

/* ── Header hero ─────────────────────────────── */
.hero{
  background:linear-gradient(135deg,var(--surf) 0%,var(--surf2) 100%);
  border:1px solid var(--bdr2);border-radius:10px;
  padding:28px 36px;margin-bottom:24px;
  position:relative;overflow:hidden;
}
.hero::before{
  content:'';position:absolute;top:-40px;right:-40px;
  width:200px;height:200px;border-radius:50%;
  background:radial-gradient(circle,rgba(201,146,42,.15) 0%,transparent 70%);
}
.hero-title{font-family:'Playfair Display',serif;font-size:2.2rem;color:var(--gold2);margin:0;}
.hero-sub{font-size:.82rem;color:var(--muted);letter-spacing:2px;text-transform:uppercase;margin:4px 0 0;}
.hero-badge{
  display:inline-block;background:rgba(201,146,42,.15);border:1px solid var(--gold);
  border-radius:20px;padding:3px 12px;font-size:.72rem;color:var(--gold2);
  letter-spacing:1px;text-transform:uppercase;margin-top:12px;
}
</style>
""",
    unsafe_allow_html=True,
)

# ════════════════════════════════════════════════════════════════════════════════
# DATA CLASSES
# ════════════════════════════════════════════════════════════════════════════════


@dataclass
class FinancingParams:
    system: str = "SAC"
    down_payment: float = 80_000.0
    term_months: int = 240
    annual_rate: float = 0.1099
    monthly_fees: float = 350.0
    indexer: str = "TR"


@dataclass
class ConsortiumParams:
    carta_value: float = 400_000.0
    admin_fee_pct: float = 0.18
    term_months: int = 200
    contemplation_month: int = 36
    lance_embutido: float = 0.0
    lance_livre: float = 50_000.0
    installment_pre: float = 2_400.0
    installment_post: float = 2_400.0
    annual_incc: float = 0.07


@dataclass
class AirbnbParams:
    daily_rate: float = 250.0
    occupancy_rate: float = 0.65
    platform_fee: float = 0.15
    management_fee: float = 0.20
    setup_cost: float = 25_000.0


@dataclass
class ConventionalParams:
    monthly_rent: float = 2_500.0
    agency_fee: float = 0.08
    vacancy_rate: float = 0.05


@dataclass
class Property:
    prop_id: int
    name: str = "Imóvel 1"
    table_value: float = 500_000.0
    amount_paid: float = 50_000.0
    balance_at_delivery: float = 400_000.0
    delivery_months: int = 24
    appreciation_annual: float = 0.06
    ir_rate: float = 0.075
    financing: FinancingParams = field(default_factory=FinancingParams)
    consortium: ConsortiumParams = field(default_factory=ConsortiumParams)
    airbnb: AirbnbParams = field(default_factory=AirbnbParams)
    conventional: ConventionalParams = field(default_factory=ConventionalParams)
    # Active selection (used during simulation)
    payment_method: str = "financing"   # financing | consortium | cash
    rental_method: str = "conventional" # airbnb | conventional


# ════════════════════════════════════════════════════════════════════════════════
# CALCULATION ENGINE
# ════════════════════════════════════════════════════════════════════════════════


def monthly_from_annual(rate: float) -> float:
    """Converte taxa anual efetiva em taxa mensal efetiva."""
    return (1.0 + rate) ** (1.0 / 12.0) - 1.0


def build_financing_schedule(p: Property, horizon: int) -> np.ndarray:
    """
    Retorna array de pagamentos[mês] para todo o horizonte.
    O financiamento começa na entrega das chaves.
    Inclui entrada no mês de entrega + parcelas nos meses seguintes.
    """
    f = p.financing
    mr = monthly_from_annual(f.annual_rate)
    principal = max(0.0, p.balance_at_delivery - f.down_payment)
    payments = np.zeros(horizon)

    dm = p.delivery_months
    if dm >= horizon:
        return payments

    # Entrada no mês de entrega
    payments[dm] = f.down_payment

    balance = principal
    for i in range(1, f.term_months + 1):
        m = dm + i
        if m >= horizon or balance <= 1e-2:
            break
        interest = balance * mr
        if f.system == "SAC":
            amort = principal / f.term_months
            payment = amort + interest + f.monthly_fees
            balance = max(0.0, balance - amort)
        else:  # Price
            if mr > 1e-9:
                n = f.term_months
                pmt = principal * mr * (1 + mr) ** n / ((1 + mr) ** n - 1)
            else:
                pmt = principal / f.term_months
            payment = pmt + f.monthly_fees
            amort = payment - interest - f.monthly_fees
            balance = max(0.0, balance - amort)
        payments[m] = payment

    return payments


def build_consortium_schedule(p: Property, horizon: int) -> Tuple[np.ndarray, np.ndarray]:
    """
    Retorna (payments, debt_balance) arrays para todo o horizonte.
    payments: valor total a sair do caixa naquele mês (inclui lance no mês de contemplação).
    debt_balance: saldo estimado da dívida do consórcio a cada mês.
    """
    c = p.consortium
    payments = np.zeros(horizon)
    debt = np.zeros(horizon)

    carta = c.carta_value

    for m in range(min(c.term_months + 1, horizon)):
        years = m // 12
        corr = (1.0 + c.annual_incc) ** years

        if m < c.contemplation_month:
            payments[m] = c.installment_pre * corr
            # Dívida estimada: reduz proporcionalmente
            debt[m] = carta * (1.0 - m / max(1, c.contemplation_month))
        elif m == c.contemplation_month:
            payments[m] = c.installment_post * corr + c.lance_livre
            debt[m] = max(0.0, carta - c.lance_livre - c.lance_embutido)
        else:
            payments[m] = c.installment_post * corr
            remaining_terms = c.term_months - m
            debt[m] = max(0.0, (carta - c.lance_livre - c.lance_embutido)
                          * remaining_terms / max(1, c.term_months - c.contemplation_month))

    # Se chaves chegam antes da contemplação: pagar saldo restante na entrega
    dm = p.delivery_months
    if dm < c.contemplation_month and dm < horizon:
        extra = max(0.0, p.balance_at_delivery - c.lance_livre - c.lance_embutido)
        payments[dm] += extra

    return payments, debt


def build_cash_schedule(p: Property, horizon: int) -> np.ndarray:
    """Pagamento à vista: débito total do saldo na entrega."""
    payments = np.zeros(horizon)
    if p.delivery_months < horizon:
        payments[p.delivery_months] = p.balance_at_delivery
    return payments


def calc_rental_income(p: Property, month: int) -> float:
    """Receita de aluguel líquida (IR, taxas, vacância). Zero antes da entrega."""
    if month < p.delivery_months:
        return 0.0
    if p.rental_method == "airbnb":
        a = p.airbnb
        gross = a.daily_rate * a.occupancy_rate * 30.0
        net = gross * (1.0 - a.platform_fee - a.management_fee) * (1.0 - p.ir_rate)
    else:
        c = p.conventional
        gross = c.monthly_rent
        net = gross * (1.0 - c.agency_fee) * (1.0 - c.vacancy_rate) * (1.0 - p.ir_rate)
    return max(0.0, net)


def calc_market_value(p: Property, month: int) -> float:
    return p.table_value * (1.0 + p.appreciation_annual) ** (month / 12.0)


def calc_debt_balance_financing(p: Property, month: int) -> float:
    """Saldo devedor do financiamento a cada mês."""
    f = p.financing
    mr = monthly_from_annual(f.annual_rate)
    principal = max(0.0, p.balance_at_delivery - f.down_payment)
    if month <= p.delivery_months:
        return principal
    periods = month - p.delivery_months
    if periods >= f.term_months:
        return 0.0
    if f.system == "SAC":
        amort_per = principal / f.term_months
        return max(0.0, principal - amort_per * periods)
    else:
        if mr > 1e-9:
            n = f.term_months
            pmt = principal * mr * (1 + mr) ** n / ((1 + mr) ** n - 1)
            balance = (principal * (1 + mr) ** periods
                       - pmt * ((1 + mr) ** periods - 1) / mr)
        else:
            balance = principal - (principal / f.term_months) * periods
        return max(0.0, balance)


# ────────────────────────────────────────────────────────────────────────────
# IRR fallback usando numpy (método de Newton simplificado)
# ────────────────────────────────────────────────────────────────────────────

def _irr_numpy(cashflows: np.ndarray, max_iter: int = 1000, tol: float = 1e-6) -> Optional[float]:
    """IRR via Newton-Raphson se numpy_financial não disponível."""
    if HAS_NPF:
        try:
            r = npf.irr(cashflows)
            if r is not None and not np.isnan(r) and not np.isinf(r):
                return float(r)
        except Exception:
            pass

    # Fallback: bisecção
    cf = np.array(cashflows, dtype=float)
    t = np.arange(len(cf))

    def npv(r):
        return np.sum(cf / (1 + r) ** t)

    try:
        lo, hi = -0.999, 10.0
        if npv(lo) * npv(hi) > 0:
            return None
        for _ in range(max_iter):
            mid = (lo + hi) / 2
            v = npv(mid)
            if abs(v) < tol:
                return mid
            if npv(lo) * v < 0:
                hi = mid
            else:
                lo = mid
        return (lo + hi) / 2
    except Exception:
        return None


# ────────────────────────────────────────────────────────────────────────────
# MAIN SIMULATION
# ────────────────────────────────────────────────────────────────────────────

def simulate(
    properties: List[Property],
    initial_capital: float,
    invest_annual_rate: float,
    ipca: float,
    tr: float,
    overdraft_monthly: float = 0.008,
    horizon: int = 120,
) -> Dict[str, Any]:
    """
    Simula o fluxo de caixa cruzado do portfólio mês a mês.

    Retorna dict com:
      df             — DataFrame mensal detalhado
      irr            — TIR anualizada (float ou None)
      final_net_worth— Patrimônio Líquido no último mês
      gap_months     — Lista de meses com caixa negativo
      max_gap        — Pior saldo de caixa (menor valor)
    """
    invest_mr = monthly_from_annual(invest_annual_rate)

    # Pré-computar cronogramas de pagamento
    pay_schedules: Dict[int, np.ndarray] = {}
    debt_schedules: Dict[int, np.ndarray] = {}

    for p in properties:
        if p.payment_method == "financing":
            pay_schedules[p.prop_id] = build_financing_schedule(p, horizon)
            debt_arr = np.array([calc_debt_balance_financing(p, m) for m in range(horizon)])
            debt_schedules[p.prop_id] = debt_arr
        elif p.payment_method == "consortium":
            pay_arr, dbt_arr = build_consortium_schedule(p, horizon)
            pay_schedules[p.prop_id] = pay_arr
            debt_schedules[p.prop_id] = dbt_arr
        else:  # cash
            pay_schedules[p.prop_id] = build_cash_schedule(p, horizon)
            debt_schedules[p.prop_id] = np.zeros(horizon)

    cash = initial_capital
    # Cash-flow para TIR: começar com saída do capital inicial
    irr_cf = np.zeros(horizon)
    irr_cf[0] -= initial_capital

    records = []
    gap_months: List[int] = []

    for month in range(horizon):
        # ── Rendimento do pool de caixa ──
        if cash > 0.0:
            invest_income = cash * invest_mr
            overdraft_cost = 0.0
        else:
            invest_income = 0.0
            overdraft_cost = abs(cash) * overdraft_monthly  # penalidade

        # ── Receita de aluguel ──
        rental_income = sum(calc_rental_income(p, month) for p in properties)

        # ── Setup de Airbnb na entrega ──
        setup_cost = sum(
            p.airbnb.setup_cost
            for p in properties
            if month == p.delivery_months and p.rental_method == "airbnb"
        )

        # ── Pagamentos do mês ──
        total_payment = sum(pay_schedules[p.prop_id][month] for p in properties)

        # ── Fluxo líquido ──
        total_income = invest_income + rental_income
        total_expense = overdraft_cost + total_payment + setup_cost
        net_flow = total_income - total_expense

        cash_before = cash
        cash += net_flow

        if cash < 0:
            gap_months.append(month)

        # ── Métricas patrimoniais ──
        mkt_value = sum(calc_market_value(p, month) for p in properties)
        total_debt = sum(debt_schedules[p.prop_id][month] for p in properties)
        liquid_cash = max(0.0, cash)
        net_worth = mkt_value + liquid_cash - total_debt

        # ── Cash-flow TIR ──
        irr_cf[month] += net_flow

        records.append(
            {
                "mes": month,
                "caixa_inicio": cash_before,
                "rend_invest": invest_income,
                "receita_aluguel": rental_income,
                "total_entradas": total_income,
                "parcelas": total_payment,
                "setup_airbnb": setup_cost,
                "juro_chq_esp": overdraft_cost,
                "total_saidas": total_expense,
                "fluxo_liquido": net_flow,
                "caixa_fim": cash,
                "valor_mercado": mkt_value,
                "divida_total": total_debt,
                "caixa_liquido": liquid_cash,
                "patrimonio_liquido": net_worth,
                "furo_caixa": cash < 0,
            }
        )

    df = pd.DataFrame(records)

    # Último mês: adicionar valor de mercado como entrada fictícia para TIR
    irr_cf[-1] += df["valor_mercado"].iloc[-1] + df["caixa_fim"].iloc[-1].clip(min=0)

    monthly_irr = _irr_numpy(irr_cf)
    irr_annual = (1 + monthly_irr) ** 12 - 1 if monthly_irr is not None else None

    return {
        "df": df,
        "irr": irr_annual,
        "final_net_worth": df["patrimonio_liquido"].iloc[-1],
        "gap_months": gap_months,
        "max_gap": float(df["caixa_fim"].min()),
    }


# ────────────────────────────────────────────────────────────────────────────
# PORTFOLIO OPTIMIZER
# ────────────────────────────────────────────────────────────────────────────

MAX_COMBOS = 512


def optimize(
    properties: List[Property],
    initial_capital: float,
    invest_rate: float,
    ipca: float,
    tr: float,
    overdraft_monthly: float,
    horizon: int,
) -> List[Dict]:
    """
    Testa permutações de (método pagamento × modalidade aluguel) para cada imóvel.
    Ordena por: (sem furos de caixa, patrimônio final, TIR).
    """
    payment_opts = ["financing", "consortium", "cash"]
    rental_opts = ["airbnb", "conventional"]

    per_prop = [list(iproduct(payment_opts, rental_opts)) for _ in properties]
    all_combos = list(iproduct(*per_prop))

    if len(all_combos) > MAX_COMBOS:
        # Amostragem determinística: pega evenly spaced
        step = len(all_combos) // MAX_COMBOS
        all_combos = all_combos[::step][:MAX_COMBOS]

    results = []
    for combo in all_combos:
        test_props = copy.deepcopy(properties)
        for i, (pm, rm) in enumerate(combo):
            test_props[i].payment_method = pm
            test_props[i].rental_method = rm
        try:
            res = simulate(
                test_props, initial_capital, invest_rate, ipca, tr,
                overdraft_monthly, horizon
            )
            results.append(
                {
                    "combo": combo,
                    "irr": res["irr"] or 0.0,
                    "final_net_worth": res["final_net_worth"],
                    "gap_count": len(res["gap_months"]),
                    "max_gap": res["max_gap"],
                    "df": res["df"],
                    "properties": test_props,
                }
            )
        except Exception:
            pass

    # Ordenar: primeiro sem furos, depois por patrimônio, depois TIR
    results.sort(
        key=lambda x: (x["gap_count"] == 0, x["final_net_worth"], x["irr"]),
        reverse=True,
    )
    return results


# ════════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ════════════════════════════════════════════════════════════════════════════════


def _init_state():
    if "properties" not in st.session_state:
        st.session_state.properties = [Property(prop_id=1, name="Imóvel A")]
    if "global_cfg" not in st.session_state:
        st.session_state.global_cfg = {
            "initial_capital": 200_000.0,
            "invest_rate": 0.1200,
            "ipca": 0.0450,
            "tr": 0.0200,
            "horizon": 120,
            "overdraft_monthly": 0.0080,
        }
    if "sim_result" not in st.session_state:
        st.session_state.sim_result = None
    if "opt_results" not in st.session_state:
        st.session_state.opt_results = None


_init_state()
props: List[Property] = st.session_state.properties
cfg: Dict = st.session_state.global_cfg


# ════════════════════════════════════════════════════════════════════════════════
# UI HELPERS
# ════════════════════════════════════════════════════════════════════════════════

PLOTLY_BASE = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(15,20,30,0.85)",
    font=dict(family="IBM Plex Sans", size=12, color="#ccd9f0"),
    margin=dict(l=10, r=10, t=45, b=10),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)

GOLD = "#c9922a"
GOLD2 = "#e8b84b"
GREEN = "#2ecc71"
RED = "#e74c3c"
BLUE = "#3498db"


def fmt_brl(v: float, decimals: int = 0) -> str:
    if abs(v) >= 1_000_000:
        return f"R$ {v/1_000_000:.2f}M"
    s = f"{abs(v):,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{'R$ ' if v >= 0 else 'R$ -'}{s}"


def pct(v: float) -> str:
    return f"{v*100:.1f}%"


def sec(title: str):
    st.markdown(f'<div class="sec-hdr">{title}</div>', unsafe_allow_html=True)


def kpi(label: str, value: str, color: str = "var(--text)"):
    st.markdown(
        f"""<div class="kpi-card">
          <div class="kpi-val" style="color:{color}">{value}</div>
          <div class="kpi-lbl">{label}</div>
        </div>""",
        unsafe_allow_html=True,
    )


def alert(msg: str, kind: str = "gold"):
    st.markdown(f'<div class="alert alert-{kind}">{msg}</div>', unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════════════════
# PROPERTY FORM
# ════════════════════════════════════════════════════════════════════════════════


def render_property_form(p: Property, kp: str):
    """Renderiza formulário completo de um imóvel. kp = key prefix único."""

    # ── Dados Básicos ──────────────────────────────────────────────────────
    sec("📋 Identificação e Dados do Imóvel")
    r1c1, r1c2, r1c3 = st.columns(3)

    with r1c1:
        p.name = st.text_input("Nome / Identificador", value=p.name, key=f"{kp}_name")
        p.table_value = st.number_input(
            "Valor de Tabela (R$)", 0.0, 50_000_000.0, p.table_value, 10_000.0, "%.0f", key=f"{kp}_tv"
        )
        p.amount_paid = st.number_input(
            "Valor Já Pago à Construtora (R$)", 0.0, 50_000_000.0, p.amount_paid, 5_000.0, "%.0f", key=f"{kp}_ap"
        )

    with r1c2:
        p.balance_at_delivery = st.number_input(
            "Saldo Devedor na Entrega (R$)", 0.0, 50_000_000.0, p.balance_at_delivery, 10_000.0, "%.0f", key=f"{kp}_bd"
        )
        p.delivery_months = int(st.number_input(
            "Prazo para Entrega (meses)", 0, 360, p.delivery_months, 1, key=f"{kp}_dm"
        ))
        p.appreciation_annual = st.number_input(
            "Valorização Anual Projetada (%)", 0.0, 30.0, p.appreciation_annual * 100, 0.5, "%.2f", key=f"{kp}_val"
        ) / 100

    with r1c3:
        p.ir_rate = st.number_input(
            "IR sobre Aluguel (%)", 0.0, 27.5, p.ir_rate * 100, 0.5, "%.2f", key=f"{kp}_ir"
        ) / 100

        pm_map = {"Financiamento Bancário": "financing", "Consórcio": "consortium", "À Vista": "cash"}
        pm_label = {v: k for k, v in pm_map.items()}[p.payment_method]
        p.payment_method = pm_map[
            st.selectbox("Modalidade de Pagamento", list(pm_map.keys()), index=list(pm_map.keys()).index(pm_label), key=f"{kp}_pm")
        ]

        rm_map = {"Aluguel Convencional": "conventional", "Airbnb / Temporada": "airbnb"}
        rm_label = {v: k for k, v in rm_map.items()}[p.rental_method]
        p.rental_method = rm_map[
            st.selectbox("Modalidade de Locação", list(rm_map.keys()), index=list(rm_map.keys()).index(rm_label), key=f"{kp}_rm")
        ]

    # ── Sub-tabs de Quitação e Locação ────────────────────────────────────
    t_quit, t_loc = st.tabs(["💳 Quitação", "🏠 Locação"])

    with t_quit:
        fc, cc = st.columns(2)

        # ── Financiamento ──
        with fc:
            sec("🏦 Financiamento Bancário")
            f = p.financing
            f.system = st.selectbox("Sistema de Amortização", ["SAC", "Price"], key=f"{kp}_fsys")
            f.down_payment = st.number_input(
                "Entrada (R$)", 0.0, p.balance_at_delivery, f.down_payment, 5_000.0, "%.0f", key=f"{kp}_fdp"
            )
            cc1, cc2 = st.columns(2)
            with cc1:
                f.term_months = int(st.number_input("Prazo (meses)", 12, 480, f.term_months, 12, key=f"{kp}_fterm"))
            with cc2:
                f.annual_rate = st.number_input(
                    "Taxa Efetiva Anual (%)", 0.0, 30.0, f.annual_rate * 100, 0.1, "%.3f", key=f"{kp}_frate"
                ) / 100
            f.monthly_fees = st.number_input(
                "Seguros + Taxas Mensais (R$)", 0.0, 10_000.0, f.monthly_fees, 50.0, "%.0f", key=f"{kp}_ffee"
            )
            f.indexer = st.selectbox("Indexador", ["TR", "IPCA"], key=f"{kp}_fidx")

            # Preview 1ª parcela
            mr = monthly_from_annual(f.annual_rate)
            principal_prev = max(0.0, p.balance_at_delivery - f.down_payment)
            if principal_prev > 0 and f.term_months > 0:
                if f.system == "SAC":
                    p1 = principal_prev / f.term_months + principal_prev * mr + f.monthly_fees
                else:
                    if mr > 1e-9:
                        p1 = principal_prev * mr * (1 + mr) ** f.term_months / ((1 + mr) ** f.term_months - 1) + f.monthly_fees
                    else:
                        p1 = principal_prev / f.term_months + f.monthly_fees
                alert(f"📊 1ª Parcela Estimada: <b>{fmt_brl(p1)}</b>", "blue")

        # ── Consórcio ──
        with cc:
            sec("🔄 Consórcio")
            c = p.consortium
            c.carta_value = st.number_input(
                "Valor da Carta (R$)", 0.0, 50_000_000.0, c.carta_value, 10_000.0, "%.0f", key=f"{kp}_ccv"
            )
            c.admin_fee_pct = st.number_input(
                "Taxa de Adm Total (%)", 0.0, 30.0, c.admin_fee_pct * 100, 0.5, "%.2f", key=f"{kp}_cadm"
            ) / 100
            cc1, cc2 = st.columns(2)
            with cc1:
                c.term_months = int(st.number_input("Prazo Total (meses)", 12, 300, c.term_months, 12, key=f"{kp}_cterm"))
                c.contemplation_month = int(st.number_input("Mês de Contemplação", 1, 300, c.contemplation_month, 1, key=f"{kp}_ccontp"))
            with cc2:
                c.lance_embutido = st.number_input("Lance Embutido (R$)", 0.0, 10_000_000.0, c.lance_embutido, 5_000.0, "%.0f", key=f"{kp}_cle")
                c.lance_livre = st.number_input("Lance Livre (R$)", 0.0, 10_000_000.0, c.lance_livre, 5_000.0, "%.0f", key=f"{kp}_cll")
            cc3, cc4 = st.columns(2)
            with cc3:
                c.installment_pre = st.number_input("Parcela Pré-Contempl (R$)", 0.0, 500_000.0, c.installment_pre, 100.0, "%.0f", key=f"{kp}_cpre")
            with cc4:
                c.installment_post = st.number_input("Parcela Pós-Contempl (R$)", 0.0, 500_000.0, c.installment_post, 100.0, "%.0f", key=f"{kp}_cpos")
            c.annual_incc = st.number_input(
                "Correção Anual INCC (%)", 0.0, 20.0, c.annual_incc * 100, 0.5, "%.2f", key=f"{kp}_cincc"
            ) / 100
            total_admin = c.carta_value * c.admin_fee_pct
            alert(f"📊 Taxa de Adm Total Estimada: <b>{fmt_brl(total_admin)}</b>", "gold")

    with t_loc:
        ac, vc = st.columns(2)

        # ── Airbnb ──
        with ac:
            sec("🏨 Airbnb / Temporada")
            a = p.airbnb
            a.daily_rate = st.number_input("Diária Média (R$)", 0.0, 10_000.0, a.daily_rate, 10.0, "%.0f", key=f"{kp}_adr")
            a.occupancy_rate = st.number_input(
                "Taxa de Ocupação (%)", 0.0, 100.0, a.occupancy_rate * 100, 1.0, "%.0f", key=f"{kp}_aocc"
            ) / 100
            c1a, c2a = st.columns(2)
            with c1a:
                a.platform_fee = st.number_input(
                    "Taxa Plataforma (%)", 0.0, 30.0, a.platform_fee * 100, 0.5, "%.1f", key=f"{kp}_aplt"
                ) / 100
            with c2a:
                a.management_fee = st.number_input(
                    "Taxa Gestora (%)", 0.0, 50.0, a.management_fee * 100, 0.5, "%.1f", key=f"{kp}_amgt"
                ) / 100
            a.setup_cost = st.number_input("Custo Setup / Mobília (R$)", 0.0, 500_000.0, a.setup_cost, 1_000.0, "%.0f", key=f"{kp}_asetup")

            # Preview receita
            gross_bnb = a.daily_rate * a.occupancy_rate * 30
            net_bnb = gross_bnb * (1 - a.platform_fee - a.management_fee) * (1 - p.ir_rate)
            alert(f"📊 Receita Líquida Mensal Estimada: <b>{fmt_brl(net_bnb)}</b> | Yield: {pct(net_bnb*12/max(1,p.table_value))} a.a.", "gold")

        # ── Convencional ──
        with vc:
            sec("🏡 Aluguel Convencional")
            cv = p.conventional
            cv.monthly_rent = st.number_input("Aluguel Mensal (R$)", 0.0, 500_000.0, cv.monthly_rent, 100.0, "%.0f", key=f"{kp}_cvr")
            c1v, c2v = st.columns(2)
            with c1v:
                cv.agency_fee = st.number_input(
                    "Taxa Imobiliária (%)", 0.0, 20.0, cv.agency_fee * 100, 0.5, "%.1f", key=f"{kp}_cvag"
                ) / 100
            with c2v:
                cv.vacancy_rate = st.number_input(
                    "Vacância Média (%)", 0.0, 50.0, cv.vacancy_rate * 100, 0.5, "%.1f", key=f"{kp}_cvvac"
                ) / 100

            net_conv = cv.monthly_rent * (1 - cv.agency_fee) * (1 - cv.vacancy_rate) * (1 - p.ir_rate)
            alert(f"📊 Receita Líquida Mensal Estimada: <b>{fmt_brl(net_conv)}</b> | Yield: {pct(net_conv*12/max(1,p.table_value))} a.a.", "gold")


# ════════════════════════════════════════════════════════════════════════════════
# CHART FUNCTIONS
# ════════════════════════════════════════════════════════════════════════════════


def chart_patrimony(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["mes"], y=df["valor_mercado"],
        name="Valor de Mercado Imóveis", fill="tozeroy",
        fillcolor="rgba(201,146,42,0.25)", line=dict(color=GOLD, width=2),
    ))
    fig.add_trace(go.Scatter(
        x=df["mes"], y=df["valor_mercado"] + df["caixa_liquido"],
        name="+ Caixa Líquido Investido", fill="tonexty",
        fillcolor="rgba(52,152,219,0.20)", line=dict(color=BLUE, width=2),
    ))
    fig.add_trace(go.Scatter(
        x=df["mes"], y=-df["divida_total"],
        name="Dívida (negativa)", fill="tozeroy",
        fillcolor="rgba(231,76,60,0.18)", line=dict(color=RED, width=1.5, dash="dash"),
    ))
    fig.add_trace(go.Scatter(
        x=df["mes"], y=df["patrimonio_liquido"],
        name="Patrimônio Líquido", line=dict(color=GREEN, width=3),
    ))
    fig.update_layout(
        title="Evolução Patrimonial — Composição Mensal",
        xaxis_title="Mês",
        yaxis_title="R$",
        **PLOTLY_BASE,
    )
    return fig


def chart_cashflow(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df["mes"], y=df["total_entradas"],
        name="Entradas", marker_color=GREEN, opacity=0.80,
    ))
    fig.add_trace(go.Bar(
        x=df["mes"], y=-df["total_saidas"],
        name="Saídas", marker_color=RED, opacity=0.80,
    ))
    # Saldo cumulativo no eixo secundário
    fig.add_trace(go.Scatter(
        x=df["mes"], y=df["caixa_fim"],
        name="Saldo Cumulativo", line=dict(color=GOLD2, width=2.5),
        yaxis="y2",
    ))
    # Sombreamento de furos de caixa
    gap_months = df[df["furo_caixa"]]["mes"].tolist()
    for gm in gap_months[:100]:
        fig.add_vrect(x0=gm - 0.5, x1=gm + 0.5, fillcolor="rgba(231,76,60,0.25)", line_width=0)

    fig.update_layout(
        title="Fluxo de Caixa Mensal (áreas vermelhas = furo de caixa)",
        barmode="relative",
        xaxis_title="Mês",
        yaxis=dict(title="Entradas / Saídas (R$)"),
        yaxis2=dict(title="Saldo Cumulativo (R$)", overlaying="y", side="right", showgrid=False),
        **PLOTLY_BASE,
    )
    return fig


def chart_cashflow_breakdown(df: pd.DataFrame) -> go.Figure:
    """Detalha composição das entradas e saídas."""
    fig = go.Figure()
    fig.add_trace(go.Bar(x=df["mes"], y=df["rend_invest"], name="Rend. Investimentos", marker_color="#3498db", opacity=0.85))
    fig.add_trace(go.Bar(x=df["mes"], y=df["receita_aluguel"], name="Receita Aluguel", marker_color="#2ecc71", opacity=0.85))
    fig.add_trace(go.Bar(x=df["mes"], y=-df["parcelas"], name="Parcelas", marker_color="#e74c3c", opacity=0.85))
    fig.add_trace(go.Bar(x=df["mes"], y=-df["setup_airbnb"], name="Setup Airbnb", marker_color="#e67e22", opacity=0.85))
    fig.add_trace(go.Bar(x=df["mes"], y=-df["juro_chq_esp"], name="Juro Chq. Especial", marker_color="#8e44ad", opacity=0.85))
    fig.update_layout(
        title="Decomposição das Entradas e Saídas",
        barmode="relative",
        xaxis_title="Mês",
        yaxis_title="R$",
        **PLOTLY_BASE,
    )
    return fig


def chart_rental_comparison(properties: List[Property]) -> go.Figure:
    names, bnb_vals, conv_vals = [], [], []
    for p in properties:
        a = p.airbnb
        gross_bnb = a.daily_rate * a.occupancy_rate * 30
        net_bnb = gross_bnb * (1 - a.platform_fee - a.management_fee) * (1 - p.ir_rate)
        cv = p.conventional
        net_conv = cv.monthly_rent * (1 - cv.agency_fee) * (1 - cv.vacancy_rate) * (1 - p.ir_rate)
        names.append(p.name)
        bnb_vals.append(net_bnb)
        conv_vals.append(net_conv)

    fig = go.Figure()
    fig.add_trace(go.Bar(x=names, y=conv_vals, name="Convencional (líq/mês)", marker_color=BLUE, opacity=0.85))
    fig.add_trace(go.Bar(x=names, y=bnb_vals, name="Airbnb (líq/mês)", marker_color=GOLD2, opacity=0.85))
    fig.update_layout(
        title="Receita Líquida Mensal: Airbnb vs Convencional por Imóvel",
        barmode="group",
        xaxis_title="Imóvel",
        yaxis_title="R$/mês (líquido IR + taxas)",
        **PLOTLY_BASE,
    )
    return fig


def chart_opt_ranking(opt_results: List[Dict], properties: List[Property]) -> go.Figure:
    top = opt_results[:10]
    labels, nws, irrs, gaps = [], [], [], []

    pm_abbr = {"financing": "FIN", "consortium": "CONS", "cash": "AVST"}
    rm_abbr = {"airbnb": "BNB", "conventional": "CONV"}

    for r in top:
        parts = [f"{p.name[:6]}:{pm_abbr[pm]}/{rm_abbr[rm]}" for p, (pm, rm) in zip(properties, r["combo"])]
        labels.append(" | ".join(parts))
        nws.append(r["final_net_worth"] / 1e6)
        irrs.append((r["irr"] or 0) * 100)
        gaps.append(r["gap_count"])

    colors = [GREEN if g == 0 else RED for g in gaps]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=labels, x=nws, orientation="h",
        marker_color=colors,
        text=[f"R$ {v:.2f}M | TIR {i:.1f}% | {g} furos" for v, i, g in zip(nws, irrs, gaps)],
        textposition="outside",
        textfont=dict(size=10),
    ))
    fig.update_layout(
        title="Ranking Top 10 Cenários — Patrimônio Final (🟢 sem furos | 🔴 com furos)",
        xaxis_title="Patrimônio Líquido Final (R$ Milhões)",
        height=max(350, len(top) * 60 + 80),
        **PLOTLY_BASE,
    )
    return fig


# ════════════════════════════════════════════════════════════════════════════════
# MAIN LAYOUT
# ════════════════════════════════════════════════════════════════════════════════

# ── Hero Header ──────────────────────────────────────────────────────────────
st.markdown(
    """
<div class="hero">
  <div class="hero-title">PortfolioRE Analytics</div>
  <div class="hero-sub">Simulação quantitativa de portfólio imobiliário</div>
  <div class="hero-badge">Fluxo de Caixa Cruzado · Otimização por Permutação · TIR · VPL</div>
</div>
""",
    unsafe_allow_html=True,
)

# ── Build tab labels ──────────────────────────────────────────────────────────
tab_labels = ["⚙️ Config. Global"] + [f"🏗️ {p.name}" for p in props] + ["📊 Resultados"]
all_tabs = st.tabs(tab_labels)

# ════════════════════════════════════════════════════════════════════════════════
# TAB 0 — CONFIGURAÇÕES GLOBAIS
# ════════════════════════════════════════════════════════════════════════════════

with all_tabs[0]:
    st.markdown("## ⚙️ Configurações Globais do Portfólio")

    g1, g2, g3 = st.columns(3)

    with g1:
        sec("💰 Capital e Carteira")
        cfg["initial_capital"] = st.number_input(
            "Capital Inicial Disponível (R$)", 0.0, 100_000_000.0,
            cfg["initial_capital"], 10_000.0, "%.0f", key="cfg_cap",
        )
        cfg["invest_rate"] = st.number_input(
            "Rendimento Bruto Anual da Carteira (%)", 0.0, 30.0,
            cfg["invest_rate"] * 100, 0.25, "%.2f", key="cfg_inv",
        ) / 100

    with g2:
        sec("📈 Índices Macroeconômicos")
        cfg["ipca"] = st.number_input(
            "IPCA Anual Projetado (%)", 0.0, 20.0,
            cfg["ipca"] * 100, 0.1, "%.2f", key="cfg_ipca",
        ) / 100
        cfg["tr"] = st.number_input(
            "Taxa Referencial (TR) Anual (%)", 0.0, 10.0,
            cfg["tr"] * 100, 0.05, "%.3f", key="cfg_tr",
        ) / 100

    with g3:
        sec("⏱️ Parâmetros da Simulação")
        cfg["horizon"] = int(st.number_input(
            "Horizonte de Simulação (meses)", 12, 360,
            cfg["horizon"], 12, key="cfg_hz",
        ))
        cfg["overdraft_monthly"] = st.number_input(
            "Penalidade Cheque Especial (% a.m.)", 0.0, 20.0,
            cfg["overdraft_monthly"] * 100, 0.1, "%.2f", key="cfg_od",
        ) / 100

    st.divider()
    sec("🏗️ Gerenciar Portfólio de Imóveis")

    ca, cr = st.columns(2)
    with ca:
        if st.button("➕  Adicionar Imóvel", use_container_width=True, type="primary"):
            new_id = max((p.prop_id for p in props), default=0) + 1
            letra = chr(ord("A") + len(props)) if len(props) < 26 else str(new_id)
            props.append(Property(prop_id=new_id, name=f"Imóvel {letra}"))
            st.rerun()

    with cr:
        if len(props) > 1:
            if st.button("➖  Remover Último Imóvel", use_container_width=True):
                props.pop()
                st.session_state.sim_result = None
                st.session_state.opt_results = None
                st.rerun()

    # Info de combinações
    n_combos = 6 ** len(props)
    if n_combos > MAX_COMBOS:
        alert(
            f"⚠️ {len(props)} imóveis → {n_combos:,} combinações possíveis. "
            f"O otimizador testará até {MAX_COMBOS} amostras representativas.",
            "gold",
        )
    else:
        alert(
            f"✅ {len(props)} imóvel(is) → <b>{n_combos}</b> combinações serão testadas na otimização.",
            "green",
        )

# ════════════════════════════════════════════════════════════════════════════════
# TABS DE IMÓVEIS (dinâmicas)
# ════════════════════════════════════════════════════════════════════════════════

for idx, p in enumerate(props):
    with all_tabs[idx + 1]:
        st.markdown(f"## 🏗️ {p.name}")
        render_property_form(p, f"p{p.prop_id}")

# ════════════════════════════════════════════════════════════════════════════════
# TAB RESULTADOS
# ════════════════════════════════════════════════════════════════════════════════

with all_tabs[-1]:
    st.markdown("## 📊 Análise e Resultados")

    # Botões de ação
    btn1, btn2 = st.columns(2)
    with btn1:
        run_sim = st.button(
            "▶️  Simular Configuração Atual",
            use_container_width=True,
            type="primary",
            help="Executa a simulação com os métodos selecionados em cada imóvel.",
        )
    with btn2:
        run_opt = st.button(
            "🔍  Otimizar Portfólio (Todas Permutações)",
            use_container_width=True,
            help="Testa todas as combinações de pagamento × aluguel e rankeia por Patrimônio e TIR.",
        )

    if run_sim:
        with st.spinner("Calculando fluxo de caixa cruzado..."):
            st.session_state.sim_result = simulate(
                props,
                cfg["initial_capital"],
                cfg["invest_rate"],
                cfg["ipca"],
                cfg["tr"],
                cfg["overdraft_monthly"],
                cfg["horizon"],
            )
        st.session_state.opt_results = None  # reset opt

    if run_opt:
        total_combos = 6 ** len(props)
        with st.spinner(f"Otimizando… testando até {min(total_combos, MAX_COMBOS)} combinações para {len(props)} imóvel(is)..."):
            opt = optimize(
                props,
                cfg["initial_capital"],
                cfg["invest_rate"],
                cfg["ipca"],
                cfg["tr"],
                cfg["overdraft_monthly"],
                cfg["horizon"],
            )
        st.session_state.opt_results = opt

        # Simula o cenário ótimo e exibe como resultado principal
        if opt:
            best_props = opt[0]["properties"]
            st.session_state.sim_result = simulate(
                best_props,
                cfg["initial_capital"],
                cfg["invest_rate"],
                cfg["ipca"],
                cfg["tr"],
                cfg["overdraft_monthly"],
                cfg["horizon"],
            )

    # ──────────────────────────────────────────────────────────────────────────
    # CONTEÚDO DOS RESULTADOS
    # ──────────────────────────────────────────────────────────────────────────

    res = st.session_state.sim_result
    opt_res = st.session_state.opt_results

    if res is None:
        # Estado vazio — placeholder
        st.markdown(
            """
            <div style="text-align:center;padding:80px 20px;color:var(--muted)">
              <div style="font-size:56px;margin-bottom:18px;opacity:.4">📈</div>
              <div style="font-family:'Playfair Display',serif;font-size:1.4rem;color:#c9922a;">
                Pronto para simular
              </div>
              <div style="font-size:.85rem;margin-top:8px;line-height:1.7">
                Configure os imóveis e clique em <b>Simular</b> para análise individual<br>
                ou <b>Otimizar</b> para descobrir o melhor cenário entre todas as permutações.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        df = res["df"]
        gap_months = res["gap_months"]
        irr = res["irr"]
        fnw = res["final_net_worth"]

        # ── Título do cenário exibido ──────────────────────────────────────
        if opt_res:
            best = opt_res[0]
            pm_l = {"financing": "Financiamento", "consortium": "Consórcio", "cash": "À Vista"}
            rm_l = {"airbnb": "Airbnb", "conventional": "Convencional"}
            combos_str = " · ".join(
                [f"{props[i].name}: {pm_l[pm]}/{rm_l[rm]}" for i, (pm, rm) in enumerate(best["combo"])]
            )
            alert(f"🏆 <b>Cenário Ótimo Exibido:</b> {combos_str}", "gold")
        else:
            pm_l = {"financing": "Financiamento", "consortium": "Consórcio", "cash": "À Vista"}
            rm_l = {"airbnb": "Airbnb", "conventional": "Convencional"}
            curr_str = " · ".join(
                [f"{p.name}: {pm_l[p.payment_method]}/{rm_l[p.rental_method]}" for p in props]
            )
            alert(f"▶️ <b>Configuração Simulada:</b> {curr_str}", "blue")

        # ── KPIs ──────────────────────────────────────────────────────────
        sec("📌 Resumo Executivo")
        k_cols = st.columns(5)
        with k_cols[0]:
            kpi("Patrimônio Líquido Final", fmt_brl(fnw), GREEN if fnw > 0 else RED)
        with k_cols[1]:
            irr_color = GREEN if irr and irr > cfg["invest_rate"] else (RED if irr and irr < 0 else GOLD2)
            kpi("TIR do Portfólio (a.a.)", pct(irr) if irr else "N/D", irr_color)
        with k_cols[2]:
            kpi("Valor de Mercado Final", fmt_brl(df["valor_mercado"].iloc[-1]), GOLD2)
        with k_cols[3]:
            kpi("Dívida Total Final", fmt_brl(df["divida_total"].iloc[-1]), RED if df["divida_total"].iloc[-1] > 0 else GREEN)
        with k_cols[4]:
            kpi("Saldo de Caixa Final", fmt_brl(df["caixa_fim"].iloc[-1]), GREEN if df["caixa_fim"].iloc[-1] >= 0 else RED)

        # ── Alertas de risco ───────────────────────────────────────────────
        sec("⚡ Alertas de Risco")
        if gap_months:
            first_gap = sorted(set(gap_months))[0]
            min_cash = res["max_gap"]
            alert(
                f"🚨 <b>FURO DE CAIXA:</b> Saldo negativo em <b>{len(set(gap_months))} meses</b> "
                f"(primeiro evento: mês {first_gap} | mínimo: {fmt_brl(min_cash)}). "
                "Aumente o capital inicial, reveja prazos ou escolha combinação mais eficiente.",
                "red",
            )
        else:
            alert("✅ <b>Fluxo de Caixa Saudável:</b> Sem déficit em nenhum mês do horizonte simulado.", "green")

        irr_bench = cfg["invest_rate"]
        if irr is not None:
            if irr > irr_bench:
                alert(
                    f"📈 <b>TIR ({pct(irr)}) &gt; Custo de Oportunidade ({pct(irr_bench)}):</b> "
                    "O portfólio destrói o benchmark de mercado. Investimento recomendado.",
                    "green",
                )
            else:
                alert(
                    f"⚠️ <b>TIR ({pct(irr)}) &lt; Custo de Oportunidade ({pct(irr_bench)}):</b> "
                    "O portfólio não supera o benchmark. Revise condições ou prazo.",
                    "gold",
                )

        # ── Veredito de Otimização ─────────────────────────────────────────
        if opt_res:
            st.divider()
            sec("🏆 Veredito do Portfólio — Recomendação por Imóvel")

            pm_full = {"financing": "🏦 Financiamento", "consortium": "🔄 Consórcio", "cash": "💵 À Vista"}
            rm_full = {"airbnb": "🏨 Airbnb", "conventional": "🏡 Convencional"}

            best = opt_res[0]
            vcols = st.columns(len(props))
            for i, p in enumerate(props):
                pm, rm = best["combo"][i]
                with vcols[i]:
                    st.markdown(
                        f"""<div class="verdict-card">
                          <div class="verdict-prop">{p.name}</div>
                          <div class="verdict-pay">{pm_full[pm]}</div>
                          <div class="verdict-rent">{rm_full[rm]}</div>
                          <div class="verdict-sub">
                            TIR: {pct(best["irr"])} &nbsp;·&nbsp;
                            Furos: {best["gap_count"]}
                          </div>
                        </div>""",
                        unsafe_allow_html=True,
                    )

            st.markdown("<br>", unsafe_allow_html=True)
            sec("📊 Ranking de Cenários — Top 10")
            st.plotly_chart(chart_opt_ranking(opt_res, props), use_container_width=True)

            # Tabela de ranking
            rank_rows = []
            for rank, r in enumerate(opt_res[:20], 1):
                row: Dict[str, Any] = {"#": rank}
                for i, (pm, rm) in enumerate(r["combo"]):
                    p = props[i]
                    row[p.name] = f"{pm[:3].upper()}/{rm[:4].upper()}"
                row["PL Final"] = fmt_brl(r["final_net_worth"])
                row["TIR"] = pct(r["irr"])
                row["Furos de Caixa"] = r["gap_count"]
                row["Caixa Mín."] = fmt_brl(r["max_gap"])
                rank_rows.append(row)

            st.dataframe(pd.DataFrame(rank_rows), use_container_width=True, hide_index=True)

        # ── Gráficos ───────────────────────────────────────────────────────
        st.divider()
        sec("📈 Evolução Patrimonial")
        st.plotly_chart(chart_patrimony(df), use_container_width=True)

        tab_cf, tab_bd, tab_rc = st.tabs(["💸 Fluxo de Caixa", "🔬 Decomposição Detalhada", "🏠 Comparativo de Locação"])
        with tab_cf:
            st.plotly_chart(chart_cashflow(df), use_container_width=True)
        with tab_bd:
            st.plotly_chart(chart_cashflow_breakdown(df), use_container_width=True)
        with tab_rc:
            st.plotly_chart(chart_rental_comparison(props), use_container_width=True)

        # ── Tabela de Auditoria ────────────────────────────────────────────
        st.divider()
        sec("📋 Tabela de Auditoria — Fluxo Mês a Mês")

        col_rename = {
            "mes": "Mês",
            "caixa_inicio": "Caixa Início",
            "rend_invest": "Rend. Investimentos",
            "receita_aluguel": "Receita Aluguel",
            "total_entradas": "Total Entradas",
            "parcelas": "Parcelas Pagas",
            "setup_airbnb": "Setup Airbnb",
            "juro_chq_esp": "Juro Chq. Esp.",
            "total_saidas": "Total Saídas",
            "fluxo_liquido": "Fluxo Líquido",
            "caixa_fim": "Caixa Fim",
            "valor_mercado": "Valor Mercado",
            "divida_total": "Dívida Total",
            "caixa_liquido": "Caixa Líquido",
            "patrimonio_liquido": "Patrimônio Líquido",
            "furo_caixa": "Furo de Caixa?",
        }

        display = df.rename(columns=col_rename).copy()
        currency_cols = [
            "Caixa Início", "Rend. Investimentos", "Receita Aluguel", "Total Entradas",
            "Parcelas Pagas", "Setup Airbnb", "Juro Chq. Esp.", "Total Saídas",
            "Fluxo Líquido", "Caixa Fim", "Valor Mercado", "Dívida Total",
            "Caixa Líquido", "Patrimônio Líquido",
        ]
        for col in currency_cols:
            display[col] = display[col].apply(lambda v: fmt_brl(v))

        with st.expander("🔍 Expandir Tabela Completa (mês a mês)", expanded=False):
            st.dataframe(display, use_container_width=True, hide_index=True, height=420)
            csv_buf = io.BytesIO()
            df.to_csv(csv_buf, index=False, encoding="utf-8-sig")
            st.download_button(
                label="⬇️  Exportar CSV Completo",
                data=csv_buf.getvalue(),
                file_name="portfoliore_simulacao.csv",
                mime="text/csv",
                use_container_width=True,
            )
