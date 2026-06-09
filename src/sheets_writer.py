"""
sheets_writer.py
Responsabilidade: registrar o resultado de cada teste analisado
em um CSV consolidado — planilha de acompanhamento do case.
"""

from datetime import datetime
from pathlib import Path
import pandas as pd


CSV_PATH = "reports/testes_consolidados.csv"

COLUNAS = [
    "data_analise",
    "parceiro",
    "periodo",
    "grupos_testados",
    "variante_vencedora",
    "margem_pct_vencedor",
    "confianca_estatistica",
    "decisao",
    "anomalias",
]


def append_result(
    parceiro: str,
    periodo: str,
    recomendacao: str,
    confianca: str,
    resultado: str,
    grupos_testados: str = "",
    margem_pct_vencedor: str = "",
    anomalias: str = "",
) -> str:
    """
    Adiciona uma linha ao CSV consolidado.
    Cria o arquivo com cabeçalho se não existir.

    Returns:
        str: caminho do CSV atualizado
    """
    Path("reports").mkdir(exist_ok=True)

    row = {
        "data_analise":         datetime.now().strftime("%Y-%m-%d %H:%M"),
        "parceiro":             parceiro,
        "periodo":              periodo,
        "grupos_testados":      grupos_testados,
        "variante_vencedora":   recomendacao,
        "margem_pct_vencedor":  margem_pct_vencedor,
        "confianca_estatistica": confianca,
        "decisao":              resultado,
        "anomalias":            anomalias,
    }

    if Path(CSV_PATH).exists():
        df = pd.read_csv(CSV_PATH)
        df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    else:
        df = pd.DataFrame([row])

    df.to_csv(CSV_PATH, index=False)
    return CSV_PATH