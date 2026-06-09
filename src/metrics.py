"""
metrics.py
----------
Responsabilidade: calcular todas as métricas de negócio por variante
a partir do dict retornado por data_loader.load_dataset().

Métricas calculadas (uma linha por grupo):
  compradores_total     → total de compradores no período
  gmv_total             → GMV acumulado (R$)
  comissao_total        → comissão total recebida pela plataforma (R$)
  cashback_total        → cashback total distribuído (R$)
  margem_liquida        → comissão − cashback (R$)
  margem_pct            → margem_liquida / comissao (%)
  cashback_pct_gmv      → cashback / GMV (%) — custo de cashback
  comissao_pct_gmv      → comissão / GMV (%) — revenue share
  gmv_por_comprador     → ticket médio (R$)
  comissao_por_comprador→ receita por comprador (R$)
  margem_por_comprador  → margem líquida por comprador (R$)
  dias_margem_negativa  → dias em que cashback > comissão
  dias_margem_zero      → dias em que cashback == comissão

Interface pública:
  compute_metrics(dataset) → DataFrame indexado por grupo
  metrics_summary(metrics_df) → dict com vencedores e grupos em risco
"""

import pandas as pd
import numpy as np


# ---------------------------------------------------------------------------
# Constantes (espelham data_loader para não criar dependência circular)
# ---------------------------------------------------------------------------

DATE_COL    = "Data"
GROUP_COL   = "Grupos de usuários"
BUYERS_COL  = "compradores"
REVENUE_COL = "comissão"
CASHBACK_COL= "cashback"
GMV_COL     = "vendas totais"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _safe_div(numerator: float, denominator: float) -> float | None:
    """Divisão segura: retorna None se denominador for 0 ou NaN."""
    if denominator is None or denominator == 0 or np.isnan(denominator):
        return None
    return numerator / denominator


def _pct(numerator: float, denominator: float) -> float | None:
    """Retorna a divisão multiplicada por 100 (percentual)."""
    result = _safe_div(numerator, denominator)
    return result * 100 if result is not None else None


# ---------------------------------------------------------------------------
# Interface pública
# ---------------------------------------------------------------------------

def compute_metrics(dataset: dict) -> pd.DataFrame:
    """
    Recebe o dict de load_dataset() e retorna um DataFrame com
    uma linha por grupo e todas as métricas calculadas.

    O DataFrame resultante tem o grupo como índice.
    """
    df = dataset["df"]

    rows = []

    for grupo in dataset["grupos"]:
        sub = df[df[GROUP_COL] == grupo].copy()

        # --- Totais ---
        compradores  = int(sub[BUYERS_COL].sum())
        gmv          = sub[GMV_COL].sum()
        comissao     = sub[REVENUE_COL].sum()
        cashback     = sub[CASHBACK_COL].sum()
        margem_liq   = comissao - cashback

        # --- Percentuais ---
        margem_pct          = _pct(margem_liq, comissao)
        cashback_pct_gmv    = _pct(cashback,   gmv)
        comissao_pct_gmv    = _pct(comissao,   gmv)

        # --- Por comprador ---
        gmv_por_comprador        = _safe_div(gmv,        compradores)
        comissao_por_comprador   = _safe_div(comissao,   compradores)
        margem_por_comprador     = _safe_div(margem_liq, compradores)

        # --- Dias com problema de margem ---
        sub["_margem_dia"] = sub[REVENUE_COL] - sub[CASHBACK_COL]
        dias_margem_neg  = int((sub["_margem_dia"] < 0).sum())
        dias_margem_zero = int((sub["_margem_dia"] == 0).sum())
        dias_total       = len(sub)

        rows.append({
            "grupo":                    grupo,
            # volumes
            "compradores_total":        compradores,
            "gmv_total":                round(gmv,       2),
            "comissao_total":           round(comissao,  2),
            "cashback_total":           round(cashback,  2),
            # margem
            "margem_liquida":           round(margem_liq, 2),
            "margem_pct":               round(margem_pct, 2) if margem_pct is not None else None,
            # eficiência de custo
            "cashback_pct_gmv":         round(cashback_pct_gmv, 2) if cashback_pct_gmv is not None else None,
            "comissao_pct_gmv":         round(comissao_pct_gmv, 2) if comissao_pct_gmv is not None else None,
            # por comprador
            "gmv_por_comprador":        round(gmv_por_comprador,      2) if gmv_por_comprador      is not None else None,
            "comissao_por_comprador":   round(comissao_por_comprador,  2) if comissao_por_comprador is not None else None,
            "margem_por_comprador":     round(margem_por_comprador,    2) if margem_por_comprador   is not None else None,
            # qualidade da margem
            "dias_total":               dias_total,
            "dias_margem_negativa":     dias_margem_neg,
            "dias_margem_zero":         dias_margem_zero,
        })

    metrics_df = pd.DataFrame(rows).set_index("grupo")
    return metrics_df


def metrics_summary(metrics_df: pd.DataFrame) -> dict:
    """
    A partir do DataFrame de métricas, identifica:
      - vencedor por margem absoluta
      - vencedor por margem percentual
      - vencedor por volume de compradores
      - vencedor por GMV
      - grupos com risco (margem_pct < 20% ou dias_margem_negativa > 0)

    Retorna um dict de fácil consumo pelo LLM e pelo relatório.
    """
    summary = {}

    summary["vencedor_margem_absoluta"] = metrics_df["margem_liquida"].idxmax()
    summary["vencedor_margem_pct"]      = metrics_df["margem_pct"].idxmax()
    summary["vencedor_compradores"]     = metrics_df["compradores_total"].idxmax()
    summary["vencedor_gmv"]             = metrics_df["gmv_total"].idxmax()

    # Grupos em risco
    em_risco = []
    for grupo, row in metrics_df.iterrows():
        razoes = []
        if row["margem_pct"] is not None and row["margem_pct"] < 20:
            razoes.append(f"margem_pct={row['margem_pct']}%")
        if row["dias_margem_negativa"] > 0:
            razoes.append(f"dias_margem_negativa={row['dias_margem_negativa']}")
        if row["dias_margem_zero"] > 0:
            razoes.append(f"dias_margem_zero={row['dias_margem_zero']}")
        if razoes:
            em_risco.append({"grupo": grupo, "razoes": razoes})

    summary["grupos_em_risco"] = em_risco

    return summary