"""
llm_analyst.py
SDK: google-genai (nova, oficial)
Instalar: pip uninstall google-generativeai -y && pip install google-genai python-dotenv
"""

import json
import os
from dotenv import load_dotenv

try:
    from google import genai
    from google.genai import types
    GEMINI_AVAILABLE = True
except (ImportError, ModuleNotFoundError):
    GEMINI_AVAILABLE = False

load_dotenv()

MODEL_NAME  = "gemini-2.0-flash-lite"
TEMPERATURE = 0.7
MAX_TOKENS  = 2048

SYSTEM_PROMPT = """Você é um analista experiente em testes A/B e cashback.
Sua tarefa é interpretar resultados de testes A/B e emitir
recomendações executivas claras, justificadas e acionáveis.

Diretrizes:
  1. Foque sempre na MARGEM LÍQUIDA (comissão - cashback) como métrica primária
  2. Identifique sinais de risco: margem < 20%, dias com margem negativa
  3. Use linguagem executiva: clara, concisa, decisiva
  4. Justifique a recomendação com números, não com suposições
  5. Mencione trade-offs (ex: mais compradores vs. margem menor)
  6. Se houver grupos em risco, sinalizar é CRÍTICO
  7. Estruture a resposta EXATAMENTE nas 3 seções abaixo, sem texto antes ou depois:

## SITUAÇÃO
(1 parágrafo descrevendo o cenário do teste)

## RECOMENDAÇÃO
(1-2 parágrafos justificando qual variante escalar, com números)

## AÇÃO
- Próximo passo imediato
- Risco principal a monitorar
- Oportunidade não explorada
"""


def _get_api_key() -> str:
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError(
            "GEMINI_API_KEY não encontrada.\n"
            "Crie um arquivo .env na raiz do projeto com:\n"
            "  GEMINI_API_KEY=sua-chave-aqui"
        )
    return key


def _build_analysis_context(analysis_data: dict) -> str:
    parceiro     = analysis_data.get("parceiro", "?")
    periodo      = analysis_data.get("periodo", {})
    grupos       = analysis_data.get("grupos", [])
    metrics_df   = analysis_data.get("metrics_df")
    stat_results = analysis_data.get("stat_results", {})
    stat_verdict = analysis_data.get("stat_verdict", {})
    anomalias    = analysis_data.get("anomalias", {})

    metrics_str = metrics_df.to_string() if metrics_df is not None else "N/A"

    comparacoes_margem = [
        c for c in stat_results.get("comparacoes", [])
        if c["metrica"] == "margem_diaria"
    ]
    comparacoes_str = "\n".join(f"  - {c['conclusao']}" for c in comparacoes_margem)
    anomalias_str   = json.dumps(anomalias, indent=2, ensure_ascii=False, default=str)

    return f"""
DADOS DO TESTE A/B
══════════════════════════════════════════════

Parceiro: {parceiro}
Período: {periodo.get('inicio')} → {periodo.get('fim')} ({periodo.get('dias')} dias)
Grupos testados: {', '.join(grupos)}

MÉTRICAS AGREGADAS (período completo)
──────────────────────────────────────
{metrics_str}

ANÁLISE ESTATÍSTICA (Margem Líquida Diária)
────────────────────────────────────────────
{comparacoes_str}

VEREDITO ESTATÍSTICO
────────────────────
Melhor grupo: {stat_verdict.get('melhor_grupo_estatistico', '?')}
Confiança: {stat_verdict.get('confianca', '?')}
Resumo: {stat_verdict.get('resumo', '?')}

ANOMALIAS DETECTADAS
────────────────────
{anomalias_str}

CONTEXTO DE NEGÓCIO
───────────────────
- Métrica primária: Margem Líquida (Comissão - Cashback)
- Objetivo: Maximizar receita da plataforma mantendo volume de compradores
- Risco crítico: Margem < 20% ou dias com cashback >= comissão
- Trade-off clássico: cashback maior atrai mais compradores mas reduz margem

Forneça a análise executiva nas 3 seções solicitadas. Cite números. Seja direto.
"""


def analyze_with_gemini(analysis_data: dict) -> dict:
    if not GEMINI_AVAILABLE:
        return {
            "narrativa":    "",
            "recomendacao": analysis_data.get("stat_verdict", {}).get("melhor_grupo_estatistico", "?"),
            "confianca":    analysis_data.get("stat_verdict", {}).get("confianca", "média"),
            "erro":         "Biblioteca google-genai não instalada. Use --skip-llm ou instale com: pip install google-genai",
        }
    
    try:
        api_key = _get_api_key()
        client  = genai.Client(api_key=api_key)
        context = _build_analysis_context(analysis_data)

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=context,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=TEMPERATURE,
                max_output_tokens=MAX_TOKENS,
            ),
        )

        narrativa    = response.text.strip() if response.text else ""
        recomendacao = analysis_data.get("stat_verdict", {}).get(
            "melhor_grupo_estatistico", "Indeterminado"
        )
        confianca = analysis_data.get("stat_verdict", {}).get("confianca", "média")

        return {
            "narrativa":    narrativa,
            "recomendacao": recomendacao,
            "confianca":    confianca,
            "erro":         None,
        }

    except Exception as e:
        import traceback
        print("\n❌ ERRO COMPLETO DO GEMINI:")
        print(traceback.format_exc())
        return {
            "narrativa":    "",
            "recomendacao": "Erro — ver log",
            "confianca":    "baixa",
            "erro":         str(e),
        }