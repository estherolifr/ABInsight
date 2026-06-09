"""
report_generator.py
Responsabilidade única: gerar um relatório HTML profissional,
presentável para um gestor, a partir dos dados e análise do LLM.

Output: arquivo HTML standalone (sem dependências externas).
"""

import json
from datetime import datetime
from pathlib import Path


def generate_html_report(
    dataset: dict,
    metrics_df,
    stat_results: dict,
    llm_analysis: dict,
    output_path: str | Path,
) -> str:
    """
    Gera um relatório HTML completo e salva no arquivo.

    Args:
        dataset: dict de load_dataset()
        metrics_df: DataFrame de compute_metrics()
        stat_results: dict de run_statistical_tests()
        llm_analysis: dict de analyze_with_gemini()
        output_path: onde salvar o HTML

    Returns:
        str: caminho do arquivo gerado
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    parceiro = dataset["parceiro"]
    periodo = dataset["periodo"]
    grupos = dataset["grupos"]
    anomalias = dataset["anomalias"]

    # --- Construir HTML ---
    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Relatório Teste A/B — {parceiro}</title>
    <style>
        :root {{
            --primary: #1f2937;
            --secondary: #6366f1;
            --success: #10b981;
            --warning: #f59e0b;
            --danger: #ef4444;
            --neutral-50: #f9fafb;
            --neutral-100: #f3f4f6;
            --neutral-200: #e5e7eb;
            --neutral-300: #d1d5db;
            --neutral-400: #9ca3af;
            --neutral-600: #4b5563;
            --neutral-800: #1f2937;
            --neutral-900: #111827;
        }}

        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            line-height: 1.6;
            color: var(--neutral-800);
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 40px 20px;
        }}

        .container {{
            max-width: 900px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.12);
            overflow: hidden;
        }}

        header {{
            background: linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}

        header h1 {{
            font-size: 32px;
            font-weight: 700;
            margin-bottom: 8px;
        }}

        header .subtitle {{
            font-size: 14px;
            opacity: 0.9;
            margin-bottom: 16px;
        }}

        header .meta {{
            display: flex;
            justify-content: center;
            gap: 24px;
            font-size: 13px;
            opacity: 0.85;
            flex-wrap: wrap;
        }}

        .content {{
            padding: 40px;
        }}

        section {{
            margin-bottom: 40px;
        }}

        section h2 {{
            font-size: 20px;
            font-weight: 600;
            color: var(--primary);
            border-bottom: 3px solid var(--secondary);
            padding-bottom: 12px;
            margin-bottom: 20px;
        }}

        section h3 {{
            font-size: 16px;
            font-weight: 600;
            color: var(--neutral-700);
            margin: 20px 0 12px 0;
        }}

        p {{
            color: var(--neutral-700);
            margin-bottom: 12px;
            line-height: 1.7;
        }}

        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}

        .metric-card {{
            background: var(--neutral-50);
            border: 1px solid var(--neutral-200);
            border-radius: 8px;
            padding: 16px;
            transition: all 0.3s ease;
        }}

        .metric-card:hover {{
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
            border-color: var(--secondary);
        }}

        .metric-card .label {{
            font-size: 12px;
            font-weight: 600;
            color: var(--neutral-500);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 6px;
        }}

        .metric-card .value {{
            font-size: 24px;
            font-weight: 700;
            color: var(--secondary);
        }}

        .metric-card.success .value {{
            color: var(--success);
        }}

        .metric-card.warning .value {{
            color: var(--warning);
        }}

        .metric-card.danger .value {{
            color: var(--danger);
        }}

        .table-wrapper {{
            width: 100%;
            overflow-x: auto;
            -webkit-overflow-scrolling: touch;
            margin: 20px 0;
            border-radius: 6px;
            border: 1px solid var(--neutral-200);
        }}

        table {{
            width: 100%;
            min-width: 720px;
            border-collapse: collapse;
        }}

        table th {{
            background: var(--neutral-100);
            color: var(--neutral-700);
            padding: 10px 12px;
            text-align: left;
            font-weight: 600;
            font-size: 12px;
            border-bottom: 2px solid var(--neutral-300);
            white-space: nowrap;
        }}

        table td {{
            padding: 10px 12px;
            border-bottom: 1px solid var(--neutral-200);
            font-size: 13px;
            white-space: nowrap;
        }}

        table tr:hover {{
            background: var(--neutral-50);
        }}

        table tr.highlight {{
            background: #d4fc79;
            font-weight: 600;
        }}

        table tr.warning {{
            background: #fef3c7;
        }}

        table tr.danger {{
            background: #fee2e2;
        }}

        .recommendation-box {{
            background: linear-gradient(135deg, var(--success) 0%, #059669 100%);
            color: white;
            padding: 24px;
            border-radius: 8px;
            margin: 20px 0;
        }}

        .recommendation-box h3 {{
            color: white;
            margin-top: 0;
        }}

        .risk-box {{
            background: linear-gradient(135deg, var(--warning) 0%, #d97706 100%);
            color: white;
            padding: 24px;
            border-radius: 8px;
            margin: 20px 0;
        }}

        .risk-box h3 {{
            color: white;
            margin-top: 0;
        }}

        .danger-box {{
            background: linear-gradient(135deg, var(--danger) 0%, #dc2626 100%);
            color: white;
            padding: 24px;
            border-radius: 8px;
            margin: 20px 0;
        }}

        .danger-box h3 {{
            color: white;
            margin-top: 0;
        }}

        .stat-badge {{
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
            margin-right: 8px;
            margin-bottom: 8px;
        }}

        .stat-badge.significant {{
            background: #d1fae5;
            color: #065f46;
        }}

        .stat-badge.not-significant {{
            background: #fee2e2;
            color: #7f1d1d;
        }}

        .stat-badge.medium {{
            background: #fef3c7;
            color: #78350f;
        }}

        .footer {{
            background: var(--neutral-50);
            border-top: 1px solid var(--neutral-200);
            padding: 20px 40px;
            text-align: center;
            font-size: 12px;
            color: var(--neutral-600);
        }}

        .timestamp {{
            color: var(--neutral-500);
            font-size: 12px;
            margin-top: 20px;
            text-align: right;
        }}

        ul {{
            margin-left: 20px;
            margin-bottom: 12px;
        }}

        ul li {{
            margin-bottom: 8px;
        }}

        .anomaly-item {{
            background: #fef2f2;
            border-left: 4px solid var(--danger);
            padding: 12px;
            margin-bottom: 8px;
            border-radius: 4px;
        }}

        code {{
            background: var(--neutral-100);
            padding: 2px 6px;
            border-radius: 4px;
            font-family: 'Monaco', 'Courier New', monospace;
            font-size: 13px;
            color: var(--secondary);
        }}

        .confidence-badge {{
            display: inline-block;
            padding: 6px 12px;
            border-radius: 20px;
            font-weight: 600;
            font-size: 13px;
        }}

        .confidence-alta {{
            background: #d1fae5;
            color: #065f46;
        }}

        .confidence-média {{
            background: #fef3c7;
            color: #78350f;
        }}

        .confidence-baixa {{
            background: #fee2e2;
            color: #7f1d1d;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>📊 Teste A/B — {parceiro}</h1>
            <div class="subtitle">Análise de Variantes de Cashback</div>
            <div class="meta">
                <span>📅 {periodo['inicio']} até {periodo['fim']}</span>
                <span>📊 {periodo['dias']} dias</span>
                <span>🎯 {len(grupos)} variantes</span>
            </div>
        </header>

        <div class="content">
            <!-- SEÇÃO 1: RESUMO EXECUTIVO -->
            <section>
                <h2>Resumo Executivo</h2>
                {_render_narrative(llm_analysis.get("narrativa", ""))}
            </section>

            <!-- SEÇÃO 2: MÉTRICAS POR GRUPO -->
            <section>
                <h2>Métricas por Grupo (Período Completo)</h2>
                {_render_metrics_table(metrics_df, grupos)}
            </section>

            <!-- SEÇÃO 3: ANÁLISE ESTATÍSTICA -->
            <section>
                <h2>Análise Estatística</h2>
                {_render_statistical_analysis(stat_results)}
            </section>

            <!-- SEÇÃO 4: RECOMENDAÇÃO FINAL -->
            <section>
                {_render_recommendation(llm_analysis, anomalias)}
            </section>

            <!-- SEÇÃO 5: ANOMALIAS (se houver) -->
            {_render_anomalies_section(anomalias)}

        </div>

        <div class="footer">
            <p>Relatório gerado automaticamente pelo sistema de análise A/B</p>
            <div class="timestamp">
                Gerado em: {datetime.now().strftime("%d/%m/%Y às %H:%M:%S")}
            </div>
        </div>
    </div>
</body>
</html>
"""

    # --- Salvar arquivo ---
    output_path.write_text(html, encoding="utf-8")
    return str(output_path)


# ---------------------------------------------------------------------------
# Helpers para renderizar seções
# ---------------------------------------------------------------------------

def _markdown_to_html(text: str) -> str:
    """Converte markdown básico retornado pelo LLM em HTML."""
    import re
    lines = text.split("\n")
    html_lines = []
    in_list = False
    for line in lines:
        stripped = line.strip()
        if not stripped:
            if in_list:
                html_lines.append("</ul>")
                in_list = False
            continue
        if stripped.startswith("### "):
            if in_list: html_lines.append("</ul>"); in_list = False
            content = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", stripped[4:])
            html_lines.append(f"<h4 style=\'margin:16px 0 8px;color:var(--primary);font-size:15px;\'>{content}</h4>")
            continue
        if stripped.startswith("## "):
            if in_list: html_lines.append("</ul>"); in_list = False
            content = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", stripped[3:])
            html_lines.append(f"<h3 style=\'margin:20px 0 10px;color:var(--secondary);font-size:16px;\'>{content}</h3>")
            continue
        if re.match(r"^[-*]\s+", stripped):
            if not in_list:
                html_lines.append("<ul style=\'margin:8px 0 8px 20px;\'>")
                in_list = True
            content = re.sub(r"^[-*]\s+", "", stripped)
            content = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", content)
            content = re.sub(r"\*(.+?)\*", r"<em>\1</em>", content)
            html_lines.append(f"<li style=\'margin-bottom:6px;\'>{content}</li>")
            continue
        if in_list: html_lines.append("</ul>"); in_list = False
        content = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", stripped)
        content = re.sub(r"\*(.+?)\*", r"<em>\1</em>", content)
        html_lines.append(f"<p>{content}</p>")
    if in_list:
        html_lines.append("</ul>")
    return "\n".join(html_lines)


def _render_narrative(narrativa: str) -> str:
    """Renderiza a narrativa do LLM convertendo markdown → HTML."""
    if not narrativa:
        return "<p style=\'color: var(--neutral-500); font-style: italic;\'>Análise indisponível</p>"
    return _markdown_to_html(narrativa)


def _render_metrics_table(metrics_df, grupos) -> str:
    """Renderiza tabela de métricas por grupo."""
    if metrics_df is None or metrics_df.empty:
        return "<p>Dados de métricas indisponíveis</p>"

    html = "<div class=\"table-wrapper\"><table>\n<thead>\n<tr>"

    # Cabeçalho
    colunas_display = [
        "Compradores",
        "GMV Total",
        "Comissão",
        "Cashback",
        "Margem Líquida",
        "Margem %",
        "Cashback/GMV",
        "GMV/Comprador",
    ]
    colunas_map = [
        "compradores_total",
        "gmv_total",
        "comissao_total",
        "cashback_total",
        "margem_liquida",
        "margem_pct",
        "cashback_pct_gmv",
        "gmv_por_comprador",
    ]

    html += f"<th>Grupo</th>"
    for col in colunas_display:
        html += f"<th>{col}</th>"
    html += "</tr>\n</thead>\n<tbody>\n"

    # Linhas
    for grupo in grupos:
        if grupo not in metrics_df.index:
            continue

        row = metrics_df.loc[grupo]

        # Destacar linha se for a melhor em margem
        melhor_margem = metrics_df["margem_liquida"].idxmax()
        row_class = "highlight" if grupo == melhor_margem else ""

        # Verificar risco
        margem_pct = row["margem_pct"]
        if margem_pct is not None and margem_pct < 20:
            row_class = "warning"
        if margem_pct == 0:
            row_class = "danger"

        html += f"<tr class='{row_class}'>\n"
        html += f"<td><strong>{grupo}</strong></td>\n"

        for col in colunas_map:
            val = row[col]
            if val is None:
                html += "<td>—</td>\n"
            elif col in ["margem_pct", "cashback_pct_gmv", "comissao_pct_gmv"]:
                html += f"<td>{val:.1f}%</td>\n"
            elif col in ["compradores_total"]:
                html += f"<td>{int(val):,}</td>\n"
            else:
                html += f"<td>R$ {val:,.2f}</td>\n"

        html += "</tr>\n"

    html += "</tbody>\n</table></div>"
    return html


def _render_statistical_analysis(stat_results: dict) -> str:
    """Renderiza análise estatística (comparações pairwise)."""
    if not stat_results.get("comparacoes"):
        return "<p>Dados estatísticos indisponíveis</p>"

    # Filtra só margem_diaria
    comparacoes_margem = [
        c for c in stat_results["comparacoes"]
        if c["metrica"] == "margem_diaria"
    ]

    if not comparacoes_margem:
        return "<p>Nenhuma comparação de margem diária disponível</p>"

    html = "<h3>Comparações Pairwise — Margem Líquida Diária</h3>\n"

    for comp in comparacoes_margem:
        g_a, g_b = comp["par"]
        sig = comp["ttest"]["significativo"]
        diff = comp["diff_absoluta"]
        diff_pct = comp["diff_pct"]
        p_val = comp["ttest"]["p_value"]

        badge_class = "significant" if sig else "not-significant"
        badge_text = "✓ Significativo" if sig else "✗ Não significativo"

        html += f"""
        <div style="margin-bottom: 16px; padding: 12px; background: var(--neutral-50); border-radius: 6px;">
            <p><strong>{g_b} vs {g_a}</strong></p>
            <p style="margin-bottom: 8px;">
                Diferença: <code>{diff:+.2f}</code> ({diff_pct:+.1f}% diário)
            </p>
            <span class="stat-badge {badge_class}">{badge_text} (p={p_val})</span>
            <p style="margin-top: 8px; font-size: 12px; color: var(--neutral-600);">
                IC 95%: [{comp['bootstrap']['ic_95_low']:.2f}, {comp['bootstrap']['ic_95_high']:.2f}]
            </p>
        </div>
        """

    return html


def _render_recommendation(llm_analysis: dict, anomalias: dict) -> str:
    """Renderiza box de recomendação final."""
    recomendacao = llm_analysis.get("recomendacao", "Indeterminado")
    confianca = llm_analysis.get("confianca", "média")

    # Detectar se há riscos críticos
    tem_margem_zero = bool(anomalias.get("margem_zero"))
    tem_margem_negativa = bool(anomalias.get("margem_negativa"))

    if tem_margem_zero or tem_margem_negativa:
        box_class = "danger-box"
        titulo = "⛔ RECOMENDAÇÃO COM RISCO CRÍTICO"
    else:
        box_class = "recommendation-box"
        titulo = "✅ RECOMENDAÇÃO"

    html = f"""
    <div class="{box_class}">
        <h3>{titulo}</h3>
        <p><strong>Escalar para 100%:</strong> {recomendacao}</p>
        <p><strong>Nível de Confiança:</strong> 
            <span class="confidence-badge confidence-{confianca}">
                {confianca.upper()}
            </span>
        </p>
    </div>
    """

    return html


def _render_anomalies_section(anomalias: dict) -> str:
    """Renderiza seção de anomalias detectadas, se houver."""
    if not anomalias or all(not v for v in anomalias.values()):
        return ""

    html = """
    <section>
        <h2>⚠️ Anomalias Detectadas</h2>
    """

    if anomalias.get("margem_zero"):
        html += f"""
        <div class="danger-box">
            <h3>Margem Zero (Cashback = Comissão)</h3>
            <p>Detectados dias em que o cashback consumiu 100% da comissão:</p>
            <ul>
        """
        for item in anomalias["margem_zero"][:5]:  # mostrar até 5
            html += f"<li>{item['Data']}: {item['Grupos de usuários']}</li>"
        if len(anomalias["margem_zero"]) > 5:
            html += f"<li>... e mais {len(anomalias['margem_zero']) - 5} dias</li>"
        html += "</ul></div>"

    if anomalias.get("margem_negativa"):
        html += f"""
        <div class="danger-box">
            <h3>Margem Negativa (Cashback > Comissão)</h3>
            <p>Detectados dias em que a operacião ficou no negativo:</p>
            <ul>
        """
        for item in anomalias["margem_negativa"][:5]:
            html += f"<li>{item['Data']}: {item['Grupos de usuários']} (R$ {item['_margem']:,.2f})</li>"
        if len(anomalias["margem_negativa"]) > 5:
            html += f"<li>... e mais {len(anomalias['margem_negativa']) - 5} dias</li>"
        html += "</ul></div>"

    if anomalias.get("nulos_monetarios"):
        html += f"""
        <div class="risk-box">
            <h3>Valores Nulos em Colunas Monetárias</h3>
            <p>Colunas com dados faltantes que podem afetar análise:</p>
            <ul>
        """
        for col, count in anomalias["nulos_monetarios"].items():
            html += f"<li>{col}: {count} valores nulos</li>"
        html += "</ul></div>"

    html += "</section>"
    return html