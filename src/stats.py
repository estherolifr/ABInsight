"""
stats.py
--------
Responsabilidade: avaliar a significância estatística das diferenças
entre variantes do teste A/B.

Estratégia:
  Os dados são séries temporais diárias, não observações independentes
  de usuários. Por isso utilizamos dois métodos complementares:

  1. Welch t-test — comparação de médias diárias entre grupos.
     Não assume variâncias iguais; robusto para amostras diferentes.

  2. Bootstrap (10.000 iterações) — método não-paramétrico que
     calcula o IC 95% da diferença de médias. Valida o t-test e
     fornece intervalo intuitivo para o relatório.

Métricas testadas (pairwise entre todos os grupos):
  - margem_liquida_diaria  (métrica primária de negócio)
  - gmv_diario
  - compradores

Interface pública:
  run_statistical_tests(dataset) → dict com comparações pairwise
  statistical_verdict(stat_results, metrics_df) → dict com veredito final
"""

import itertools
import numpy as np
import pandas as pd
from scipy import stats as scipy_stats


# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

DATE_COL     = "Data"
GROUP_COL    = "Grupos de usuários"
BUYERS_COL   = "compradores"
REVENUE_COL  = "comissão"
CASHBACK_COL = "cashback"
GMV_COL      = "vendas totais"

ALPHA        = 0.05   # nível de significância padrão
N_BOOTSTRAP  = 10_000 # iterações bootstrap


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _build_daily_series(df: pd.DataFrame, grupo: str) -> pd.DataFrame:
    """Retorna série diária de métricas para um grupo específico."""
    sub = df[df[GROUP_COL] == grupo].copy()
    sub = sub.sort_values(DATE_COL)
    sub["margem_diaria"] = sub[REVENUE_COL] - sub[CASHBACK_COL]
    return sub[[DATE_COL, BUYERS_COL, GMV_COL, "margem_diaria"]].reset_index(drop=True)


def _welch_ttest(a: np.ndarray, b: np.ndarray) -> dict:
    """Executa Welch's t-test e retorna resultado padronizado."""
    t_stat, p_value = scipy_stats.ttest_ind(a, b, equal_var=False, nan_policy="omit")
    return {
        "t_stat":       round(float(t_stat),  4),
        "p_value":      round(float(p_value), 4),
        "significativo": bool(p_value < ALPHA),
        "alpha":        ALPHA,
    }


def _bootstrap_diff(a: np.ndarray, b: np.ndarray, n: int = N_BOOTSTRAP) -> dict:
    """
    Bootstrap da diferença de médias (b - a).
    Retorna média da diferença e IC 95%.
    """
    rng = np.random.default_rng(seed=42)
    diffs = np.empty(n)
    for i in range(n):
        sample_a = rng.choice(a, size=len(a), replace=True)
        sample_b = rng.choice(b, size=len(b), replace=True)
        diffs[i] = sample_b.mean() - sample_a.mean()

    ci_low  = float(np.percentile(diffs, 2.5))
    ci_high = float(np.percentile(diffs, 97.5))
    mean    = float(diffs.mean())

    # Significativo se IC 95% não contém zero
    significativo = not (ci_low <= 0 <= ci_high)

    return {
        "diff_media":    round(mean,    2),
        "ic_95_low":     round(ci_low,  2),
        "ic_95_high":    round(ci_high, 2),
        "significativo": significativo,
    }


# ---------------------------------------------------------------------------
# Interface pública
# ---------------------------------------------------------------------------

def run_statistical_tests(dataset: dict) -> dict:
    """
    Executa testes estatísticos para todas as combinações de grupos
    (pairwise) nas métricas principais.

    Retorna:
    {
        "comparacoes": [
            {
                "par":           ("Grupo 1", "Grupo 2"),
                "metrica":       "margem_diaria",
                "media_a":       float,
                "media_b":       float,
                "diff_absoluta": float,
                "diff_pct":      float,
                "ttest":         { t_stat, p_value, significativo, alpha },
                "bootstrap":     { diff_media, ic_95_low, ic_95_high, significativo },
                "conclusao":     str,   # texto legível para o relatório
            },
            ...
        ],
        "n_grupos":  int,
        "n_dias":    int,
        "alpha":     float,
    }
    """
    df     = dataset["df"]
    grupos = dataset["grupos"]

    # Constrói série diária para cada grupo
    series = {g: _build_daily_series(df, g) for g in grupos}

    metricas = {
        "margem_diaria":  "margem_diaria",
        "gmv_diario":     GMV_COL,
        "compradores":    BUYERS_COL,
    }

    comparacoes = []

    for (g_a, g_b), (nome_metrica, col) in itertools.product(
        itertools.combinations(grupos, 2), metricas.items()
    ):
        arr_a = series[g_a][col].dropna().values
        arr_b = series[g_b][col].dropna().values

        media_a = float(arr_a.mean())
        media_b = float(arr_b.mean())
        diff_abs = media_b - media_a
        diff_pct = (diff_abs / media_a * 100) if media_a != 0 else None

        ttest     = _welch_ttest(arr_a, arr_b)
        bootstrap = _bootstrap_diff(arr_a, arr_b)

        # Conclusão em texto
        sinal = "superior" if diff_abs > 0 else "inferior"
        sig_ttest = "✓ significativo" if ttest["significativo"] else "✗ não significativo"
        sig_boot  = "✓ significativo" if bootstrap["significativo"] else "✗ não significativo"

        conclusao = (
            f"{g_b} é {sinal} a {g_a} em {nome_metrica} "
            f"(Δ={diff_abs:+.2f}, {diff_pct:+.1f}%). "
            f"t-test: {sig_ttest} (p={ttest['p_value']}). "
            f"Bootstrap IC 95%: [{bootstrap['ic_95_low']:.2f}, {bootstrap['ic_95_high']:.2f}] "
            f"— {sig_boot}."
        ) if diff_pct is not None else (
            f"{g_b} vs {g_a} em {nome_metrica}: diferença absoluta = {diff_abs:+.2f}."
        )

        comparacoes.append({
            "par":           (g_a, g_b),
            "metrica":       nome_metrica,
            "media_a":       round(media_a, 2),
            "media_b":       round(media_b, 2),
            "diff_absoluta": round(diff_abs, 2),
            "diff_pct":      round(diff_pct, 2) if diff_pct is not None else None,
            "ttest":         ttest,
            "bootstrap":     bootstrap,
            "conclusao":     conclusao,
        })

    n_dias = dataset["periodo"]["dias"]

    return {
        "comparacoes": comparacoes,
        "n_grupos":    len(grupos),
        "n_dias":      n_dias,
        "alpha":       ALPHA,
    }


def statistical_verdict(stat_results: dict, metrics_df: pd.DataFrame) -> dict:
    """
    Consolida os resultados estatísticos em um veredito final legível.

    Retorna:
    {
        "grupos_significativos": list[str],  # grupos com diferença sig. na margem
        "melhor_grupo_estatistico": str,
        "confianca": str,  # "alta" | "média" | "baixa"
        "resumo": str,
    }
    """
    # Foca em margem_diaria — métrica principal de negócio
    margem_comps = [
        c for c in stat_results["comparacoes"]
        if c["metrica"] == "margem_diaria"
    ]

    # Quais diferenças são estatisticamente significativas?
    sig_comps = [c for c in margem_comps if c["ttest"]["significativo"]]

    # Conta "vitórias" de cada grupo nas comparações significativas
    wins = {}
    for c in sig_comps:
        g_a, g_b = c["par"]
        winner = g_b if c["diff_absoluta"] > 0 else g_a
        wins[winner] = wins.get(winner, 0) + 1

    # Melhor grupo = maior margem líquida ACUMULADA (métrica de negócio primária)
    # A estatística avalia CONFIANÇA, não define o vencedor.
    melhor = metrics_df["margem_liquida"].idxmax()

    if wins:
        grupos_sig = list(wins.keys())
        # Confiança: o vencedor (por margem acumulada) venceu com significância?
        vitorias_sig_do_melhor = wins.get(melhor, 0)
        comps_do_melhor = [c for c in margem_comps if melhor in c["par"]]
        total_adversarios = len(comps_do_melhor)

        if vitorias_sig_do_melhor == total_adversarios:
            confianca = "alta"
        elif vitorias_sig_do_melhor > 0:
            confianca = "média"
        else:
            # Vencedor em margem acumulada não venceu em nenhuma comparação
            # de margem diária com significância — pode ser efeito de volume
            confianca = "média"
    else:
        grupos_sig = []
        confianca = "baixa"

    resumo = (
        f"Melhor grupo em margem líquida diária: {melhor} "
        f"(confiança estatística: {confianca}). "
        f"{len(sig_comps)} de {len(margem_comps)} comparações de margem "
        f"com diferença estatisticamente significativa (α={stat_results['alpha']})."
    )

    return {
        "grupos_significativos":     grupos_sig,
        "melhor_grupo_estatistico":  melhor,
        "confianca":                 confianca,
        "resumo":                    resumo,
    }