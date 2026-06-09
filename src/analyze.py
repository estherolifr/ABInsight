#!/usr/bin/env python3
"""
analyze.py
----------
Entrypoint da solução de análise automatizada de testes A/B de cashback.
 
Orquestra o pipeline completo em 4 etapas:
  1. Carregamento e limpeza do CSV       (data_loader)
  2. Cálculo de métricas de negócio      (metrics)
  3. Testes de significância estatística  (stats)
  4. Análise narrativa por IA            (llm_analyst — Gemini)
  5. Geração do relatório HTML           (report_generator)
  6. Registro no CSV consolidado         (sheets_writer)
 
A mesma solução processa qualquer dataset no schema padrão
sem alteração de código — basta indicar o arquivo.
 
Uso:
  python analyze.py --file data/dataset_01_parceiroA.csv
  python analyze.py --file data/dataset_02_parceiroB.csv
  python analyze.py --file data/dataset_03_parceiroC.csv
  python analyze.py --file data/dataset_01_parceiroA.csv --skip-llm
  python analyze.py --file data/dataset_01_parceiroA.csv --output reports/custom.html
 
Flags:
  --file,   -f  (obrigatório) caminho do CSV de entrada
  --output, -o  caminho do HTML de saída (padrão: reports/report_PARCEIRO.html)
  --skip-llm    pula a chamada à API do Gemini (útil para testes offline)
 
Dependências:
  pip install pandas scipy google-genai python-dotenv
 
Configuração:
  Crie um arquivo .env na raiz com:
    GEMINI_API_KEY=sua-chave-aqui
"""
 
import sys
import argparse
from pathlib import Path
 
sys.path.insert(0, str(Path(__file__).parent / "src"))
 
from data_loader import load_dataset
from metrics import compute_metrics, metrics_summary
from stats import run_statistical_tests, statistical_verdict
from llm_analyst import analyze_with_gemini
from report_generator import generate_html_report
from sheets_writer import append_result
 
 
def main():
    parser = argparse.ArgumentParser(
        description="Análise automática de testes A/B de cashback",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  python analyze.py --file data/dataset_01_parceiroA.csv
  python analyze.py --file data/dataset_02_parceiroB.csv --output reports/parceiro_b.html
  python analyze.py --file data/dataset_03_parceiroC.csv --skip-llm
        """,
    )
    parser.add_argument("--file", "-f", required=True, help="Caminho do CSV de entrada")
    parser.add_argument("--output", "-o", default=None, help="Caminho do HTML de saída")
    parser.add_argument("--skip-llm", action="store_true", help="Pula análise com LLM")
    args = parser.parse_args()
 
    input_file = Path(args.file)
    if not input_file.exists():
        print(f"❌ Arquivo não encontrado: {input_file}")
        sys.exit(1)
 
    # ── FASE 1a: Carregamento ──────────────────────────────────────────────
    print(f"\n📂 Carregando: {input_file}")
    try:
        dataset = load_dataset(input_file)
    except Exception as e:
        print(f"❌ Erro ao carregar dados: {e}")
        sys.exit(1)
 
    print(f"✓ Parceiro : {dataset['parceiro']}")
    print(f"✓ Grupos   : {dataset['grupos']}")
    print(f"✓ Período  : {dataset['periodo']['inicio']} → {dataset['periodo']['fim']}")
    if dataset["anomalias"]:
        print(f"⚠ Anomalias: {list(dataset['anomalias'].keys())}")
 
    # ── FASE 1b: Métricas ─────────────────────────────────────────────────
    print("\n📊 Calculando métricas...")
    try:
        metrics_df = compute_metrics(dataset)
        summary    = metrics_summary(metrics_df)
        print(f"✓ Métricas calculadas para {len(metrics_df)} grupos")
        print(f"  Vencedor em margem: {summary['vencedor_margem_absoluta']}")
    except Exception as e:
        print(f"❌ Erro ao calcular métricas: {e}")
        sys.exit(1)
 
    # ── FASE 1c: Estatística ──────────────────────────────────────────────
    print("\n📈 Executando testes estatísticos...")
    try:
        stat_results = run_statistical_tests(dataset)
        stat_verd    = statistical_verdict(stat_results, metrics_df)
        print(f"✓ Testes concluídos ({len(stat_results['comparacoes'])} comparações)")
        print(f"  Confiança: {stat_verd['confianca']}")
    except Exception as e:
        print(f"❌ Erro em testes estatísticos: {e}")
        sys.exit(1)
 
    # ── FASE 2a: LLM ──────────────────────────────────────────────────────
    llm_analysis = {
        "narrativa":    "",
        "recomendacao": stat_verd.get("melhor_grupo_estatistico", "?"),
        "confianca":    stat_verd.get("confianca", "média"),
        "erro":         None,
    }
 
    if not args.skip_llm:
        print("\n🤖 Analisando com Gemini...")
        try:
            analysis_data = {
                "parceiro":     dataset["parceiro"],
                "periodo":      dataset["periodo"],
                "grupos":       dataset["grupos"],
                "metrics_df":   metrics_df,
                "stat_results": stat_results,
                "stat_verdict": stat_verd,
                "anomalias":    dataset["anomalias"],
            }
            llm_analysis = analyze_with_gemini(analysis_data)
            if llm_analysis.get("erro"):
                print(f"⚠ Gemini erro: {llm_analysis['erro']}")
                print("  Continuando com análise baseada em métricas...")
            else:
                print("✓ Análise do Gemini concluída")
        except Exception as e:
            print(f"⚠ Erro ao integrar Gemini: {e}")
    else:
        print("\n⊘ Análise com LLM skipped (--skip-llm)")
 
    # ── FASE 2b: Relatório HTML ───────────────────────────────────────────
    print("\n📄 Gerando relatório HTML...")
 
    if args.output:
        output_file = args.output
    else:
        partner_letter = dataset["parceiro"].split()[-1]
        output_file = f"reports/report_parceiro{partner_letter}.html"
 
    try:
        output_path = generate_html_report(
            dataset=dataset,
            metrics_df=metrics_df,
            stat_results=stat_results,
            llm_analysis=llm_analysis,
            output_path=output_file,
        )
        print(f"✓ Relatório salvo: {output_path}")
    except Exception as e:
        print(f"❌ Erro ao gerar relatório: {e}")
        sys.exit(1)
 
    # ── FASE 2c: CSV Consolidado ──────────────────────────────────────────
    print("\n📝 Registrando no CSV consolidado...")
 
    recomendacao_final = (
        llm_analysis["recomendacao"]
        if not llm_analysis.get("erro")
        else stat_verd["melhor_grupo_estatistico"]
    )
    confianca_final = (
        llm_analysis["confianca"]
        if not llm_analysis.get("erro")
        else stat_verd["confianca"]
    )
 
    margem_pct_str = ""
    try:
        margem_pct_str = f"{metrics_df.loc[recomendacao_final, 'margem_pct']:.1f}%"
    except Exception:
        pass
 
    anomalias_str = ", ".join(dataset["anomalias"].keys()) if dataset.get("anomalias") else "nenhuma"
 
    csv_path = append_result(
        parceiro=dataset["parceiro"],
        periodo=f"{dataset['periodo']['inicio']} a {dataset['periodo']['fim']} ({dataset['periodo']['dias']} dias)",
        recomendacao=recomendacao_final,
        confianca=confianca_final,
        resultado=f"Escalar {recomendacao_final}",
        grupos_testados=", ".join(dataset["grupos"]),
        margem_pct_vencedor=margem_pct_str,
        anomalias=anomalias_str,
    )
    print(f"✓ CSV atualizado: {csv_path}")
 
    # ── Resumo Final ──────────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("RESUMO DA ANÁLISE")
    print("=" * 60)
    print(f"Parceiro          : {dataset['parceiro']}")
    print(f"Período           : {dataset['periodo']['dias']} dias")
    print(f"Grupos analisados : {', '.join(dataset['grupos'])}")
    print(f"Recomendação      : Escalar {recomendacao_final}")
    print(f"Confiança         : {confianca_final.upper()}")
    print(f"Relatório         : {output_path}")
    print(f"CSV consolidado   : {csv_path}")
    print("=" * 60 + "\n")
 
    return 0
 
 
if __name__ == "__main__":
    sys.exit(main())
 