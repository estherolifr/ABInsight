"""
data_loader.py
--------------
Responsabilidade: ler um CSV de teste A/B e retornar um DataFrame
limpo, tipado e enriquecido com metadados.

Funcionalidades:
  - Parsing de valores monetários brasileiros (R$ 1.234,56 → float)
  - Validação do schema obrigatório
  - Detecção de anomalias: margem negativa, margem zero, nulos
  - Suporte a qualquer número de grupos (2, 3, ...)

Interface pública:
  load_dataset(filepath) → dict com chaves:
    df        : DataFrame limpo e tipado
    parceiro  : str
    grupos    : list[str]
    periodo   : dict {inicio, fim, dias}
    anomalias : dict (vazio se nenhuma)
    filepath  : str
"""

import re
import pandas as pd
from pathlib import Path


# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

MONETARY_COLS = ["comissão", "cashback", "vendas totais"]
DATE_COL      = "Data"
GROUP_COL     = "Grupos de usuários"
PARTNER_COL   = "Parceiro"
BUYERS_COL    = "compradores"

REQUIRED_COLS = [DATE_COL, GROUP_COL, PARTNER_COL, BUYERS_COL] + MONETARY_COLS


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _parse_brl(value) -> float | None:
    """
    Converte uma string monetária brasileira para float.

    Exemplos aceitos:
        'R$ 1.234,56'  →  1234.56
        'R$1234'       →  1234.0
        'R$ 230.953'   →  230953.0
        '5.000'        →  5000.0
        ''             →  None
        NaN            →  None
    """
    if pd.isna(value):
        return None

    s = str(value).strip()

    if s == "" or s == "-":
        return None

    # Remove prefixo R$ (com ou sem espaço)
    s = re.sub(r"R\$\s*", "", s)

    # Se contém vírgula → formato brasileiro completo (1.234,56)
    if "," in s:
        s = s.replace(".", "")   # remove pontos de milhar
        s = s.replace(",", ".")  # vírgula decimal → ponto
    else:
        # Sem vírgula: ponto é separador de milhar (ex: "230.953")
        # Regra: se houver exatamente um ponto e 3 dígitos após → milhar
        # Caso contrário trata como decimal (improvável nos dados, mas defensivo)
        if s.count(".") == 1:
            _, decimais = s.split(".")
            if len(decimais) == 3:
                s = s.replace(".", "")  # é milhar → remove
            # else: deixa como está (é decimal → ex: "1234.5")
        elif s.count(".") > 1:
            s = s.replace(".", "")  # múltiplos pontos → todos são milhar

    try:
        return float(s)
    except ValueError:
        return None


def _validate_columns(df: pd.DataFrame, filepath: str) -> None:
    """Verifica que todas as colunas obrigatórias existem."""
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing:
        raise ValueError(
            f"[data_loader] Colunas ausentes em '{filepath}': {missing}\n"
            f"Colunas encontradas: {df.columns.tolist()}"
        )


def _report_anomalies(df: pd.DataFrame) -> dict:
    """
    Detecta e retorna anomalias que o relatório deve destacar.
    Não lança exceções — apenas documenta.
    """
    anomalies = {}

    # Margem negativa por dia
    df_anom = df.copy()
    df_anom["_margem"] = df_anom["comissão"] - df_anom["cashback"]
    neg_margin = df_anom[df_anom["_margem"] < 0]
    if not neg_margin.empty:
        anomalies["margem_negativa"] = neg_margin[
            [DATE_COL, GROUP_COL, "comissão", "cashback", "_margem"]
        ].to_dict(orient="records")

    # Grupos com margem zero (cashback == comissão)
    zero_margin = df_anom[df_anom["_margem"] == 0]
    if not zero_margin.empty:
        anomalies["margem_zero"] = zero_margin[
            [DATE_COL, GROUP_COL, "comissão", "cashback"]
        ].to_dict(orient="records")

    # Valores nulos após parse
    null_counts = df[MONETARY_COLS].isnull().sum()
    null_dict = {col: int(cnt) for col, cnt in null_counts.items() if cnt > 0}
    if null_dict:
        anomalies["nulos_monetarios"] = null_dict

    # Compradores zero (divisão por zero em ticket médio)
    zero_buyers = df[df[BUYERS_COL] == 0]
    if not zero_buyers.empty:
        anomalies["compradores_zero"] = len(zero_buyers)

    return anomalies


# ---------------------------------------------------------------------------
# Interface pública
# ---------------------------------------------------------------------------

def load_dataset(filepath: str | Path) -> dict:
    """
    Lê um CSV de teste A/B e retorna um dicionário com:

        {
            "df":        DataFrame limpo e tipado,
            "parceiro":  str (ex: "Parceiro A"),
            "grupos":    list[str] (ex: ["Grupo 1", "Grupo 2", "Grupo 3"]),
            "periodo":   {"inicio": date, "fim": date, "dias": int},
            "anomalias": dict com anomalias detectadas (vazio se nenhuma),
            "filepath":  str do caminho original,
        }

    Lança ValueError se o arquivo não existir ou tiver schema inválido.
    """
    filepath = Path(filepath)

    if not filepath.exists():
        raise ValueError(f"[data_loader] Arquivo não encontrado: {filepath}")

    # --- Leitura ---
    df = pd.read_csv(filepath)

    # --- Validação de schema ---
    _validate_columns(df, str(filepath))

    # --- Parsing de tipos ---
    df[DATE_COL] = pd.to_datetime(df[DATE_COL], format="%Y-%m-%d", errors="coerce")

    for col in MONETARY_COLS:
        df[col] = df[col].apply(_parse_brl)

    # compradores já vem como int; garante numérico
    df[BUYERS_COL] = pd.to_numeric(df[BUYERS_COL], errors="coerce").fillna(0).astype(int)

    # --- Metadados ---
    parceiro = df[PARTNER_COL].dropna().unique()
    if len(parceiro) != 1:
        raise ValueError(
            f"[data_loader] Esperado 1 parceiro por arquivo, encontrado: {parceiro}"
        )
    parceiro = parceiro[0]

    grupos = sorted(df[GROUP_COL].dropna().unique().tolist())

    periodo = {
        "inicio": df[DATE_COL].min().date(),
        "fim":    df[DATE_COL].max().date(),
        "dias":   df[DATE_COL].nunique(),
    }

    # --- Detecção de anomalias ---
    anomalias = _report_anomalies(df)

    return {
        "df":        df,
        "parceiro":  parceiro,
        "grupos":    grupos,
        "periodo":   periodo,
        "anomalias": anomalias,
        "filepath":  str(filepath),
    }