# Análise Automatizada de Testes A/B de Cashback

## 📋 Visão Geral

Solução reutilizável para análise automática de testes A/B de variantes de cashback. A ferramenta processa datasets com o mesmo schema, calcula métricas de negócio, executa testes estatísticos e gera:

- ✅ Relatório HTML executivo (apresentável para gestor)
- ✅ Análise narrativa com recomendação acionável
- ✅ Registro consolidado em planilha (CSV/Google Sheets)

**Pergunta central:** "Dado esse teste A/B, qual variante de cashback devemos escalar pra 100% do tráfego?"

---

## 🚀 Quick Start

### 1. Instalação

```bash
# Clonar repositório
git clone <seu-repo-github>
cd analise-cashback-ab

# Criar ambiente virtual
python -m venv .venv

# Ativar (Windows PowerShell)
.\.venv\Scripts\Activate.ps1

# Ativar (Linux/macOS)
source .venv/bin/activate

# Instalar dependências
pip install -r requirements.txt
```

### 2. Configuração (Opcional — Análise com IA)

**A solução funciona 100% offline sem configuração adicional.**

Para ativar análise narrativa com IA (Gemini), crie arquivo `.env`:

```env
GEMINI_API_KEY=sua-chave-aqui
```

⚠️ **Nota sobre Quotas da API Gemini:**
- A API Gemini tem quotas gratuitas limitadas (15 requisições/minuto, 1M tokens/dia)
- Em ambiente de teste/desenvolvimento, essas quotas podem ser esgotadas rapidamente
- A solução funciona normalmente sem a API (modo offline)
- Os relatórios HTML são gerados com ou sem análise de IA

### 3. Executar

Processar um teste A/B:

```bash
python analyze.py --file data/dataset_01_parceiroA.csv
```

Flags disponíveis:

```bash
python analyze.py --file data/dataset_01_parceiroA.csv          # Análise com IA (se API disponível)
python analyze.py --file data/dataset_02_parceiroB.csv --skip-llm  # Modo offline (sem IA)
python analyze.py --file data/dataset_03_parceiroC.csv -o reports/custom.html  # Output customizado
```

**Modo padrão:** Tenta usar API Gemini. Se quota esgotada, continua com análise baseada em métricas.

---

## 📊 Pipeline de Análise

A solução executa 6 fases automaticamente:

### Fase 1: Carregamento e Validação
- Parse de valores monetários brasileiros (R$ 1.234,56)
- Validação de schema obrigatório
- Detecção de anomalias (margem negativa, valores nulos)

### Fase 2: Cálculo de Métricas de Negócio
Para cada variante, calcula:

| Métrica | Descrição |
|---------|-----------|
| **Compradores Total** | Total de usuários únicos que compraram |
| **GMV Total** | Valor total de vendas acumulado (R$) |
| **Comissão Total** | Receita da plataforma (R$) |
| **Cashback Total** | Custo com usuários (R$) |
| **Margem Líquida** | Comissão − Cashback (R$) |
| **Margem %** | Margem / Comissão (%) — *métrica primária* |
| **Cashback/GMV** | Custo de cashback relativo ao volume |
| **GMV/Comprador** | Ticket médio (R$) |

### Fase 3: Testes Estatísticos
- **Wilcoxon signed-rank test** na margem diária (teste não-paramétrico)
- **Cohen's d** para effect size
- **P-value** para significância (α = 0.05)

### Fase 4: Análise Narrativa (Opcional)
- Interpretação contextualizada dos resultados
- Recomendação justificada com números
- Identificação de riscos e próximos passos

### Fase 5: Geração de Relatório HTML
- Design profissional, responsivo
- Tabelas de métricas interativas
- Visualização de anomalias
- Recomendação em destaque

### Fase 6: Registro Consolidado
- Atualização automática do CSV de acompanhamento
- Histórico de todos os testes rodados

---

## 📁 Estrutura do Projeto

```
├── analyze.py                 # Entrypoint — orquestra pipeline
├── requirements.txt           # Dependências Python
├── README.md                  # Este arquivo
├── .env                       # Configurações (git-ignored)
├── .gitignore                 # Arquivos ignorados
├── data/
│   ├── dataset_01_parceiroA.csv
│   ├── dataset_02_parceiroB.csv
│   └── dataset_03_parceiroC.csv
├── reports/
│   ├── report_parceiroA.html  # Relatório gerado
│   ├── report_parceiroB.html
│   ├── report_parceiroC.html
│   └── testes_consolidados.csv  # Histórico de testes
├── src/
│   ├── data_loader.py         # Parse e validação de CSV
│   ├── metrics.py             # Cálculo de métricas
│   ├── stats.py               # Testes estatísticos
│   ├── llm_analyst.py         # Análise narrativa (opcional)
│   ├── report_generator.py    # Geração de HTML
│   └── sheets_writer.py       # Registro em planilha
└── templates/
    └── report_template.md     # Template de análise
```

---

## 🔄 Schema de Input

Todos os datasets seguem o mesmo schema (CSV):

| Coluna | Tipo | Descrição |
|--------|------|-----------|
| `Data` | YYYY-MM-DD | Data da observação |
| `Grupos de usuários` | string | Variante do teste (Grupo 1, Grupo 2, ...) |
| `Parceiro` | string | Identificador do parceiro (A, B, C) |
| `compradores` | int | Usuários únicos que compraram no dia |
| `comissão` | string (R$) | Comissão paga pelo parceiro |
| `cashback` | string (R$) | Cashback distribuído aos usuários |
| `vendas totais` | string (R$) | GMV (valor total de vendas) |

**Exemplo de linha:**
```
2025-01-15,Grupo 1,Parceiro A,1250,"R$ 15.430,50","R$ 3.200,00","R$ 42.100,00"
```

---

## 📤 Output

### 1. Relatório HTML
**Arquivo:** `reports/report_parceiroX.html`

- Resumo executivo com análise narrativa
- Tabela comparativa de métricas por grupo
- Análise estatística com p-values
- Recomendação destacada
- Seção de anomalias detectadas
- Timestamp de geração

### 2. CSV Consolidado
**Arquivo:** `reports/testes_consolidados.csv`

Histórico de todos os testes rodados:

| Campo | Exemplo |
|-------|---------|
| `data_analise` | 2025-01-15 14:30 |
| `parceiro` | Parceiro A |
| `periodo` | 2025-01-01 a 2025-01-31 (31 dias) |
| `grupos_testados` | Grupo 1, Grupo 2, Grupo 3 |
| `variante_vencedora` | Grupo 2 |
| `margem_pct_vencedor` | 28.5% |
| `confianca_estatistica` | alta |
| `decisao` | Escalar Grupo 2 |
| `anomalias` | nenhuma |

---

## ⚙️ Dependências

**Essenciais (para pipeline completo offline):**
- **pandas** — manipulação de dados
- **numpy** — operações numéricas
- **scipy** — testes estatísticos

**Opcionais (para análise narrativa com IA):**
- **python-dotenv** — gerenciamento de .env
- **google-genai** — integração com Gemini API

Instalar com:
```bash
pip install -r requirements.txt
```

Ou instalar apenas dependências essenciais:
```bash
pip install pandas numpy scipy
```

---

## 🎯 Lógica de Decisão

A recomendação segue esta hierarquia:

1. **Se há diferença estatisticamente significante (p < 0.05):**
   - → Recomenda grupo com maior margem %
   - → Confiança: **ALTA**

2. **Se NÃO há significância:**
   - → Recomenda grupo com melhor margem absoluta
   - → Confiança: **MÉDIA**

3. **Se há anomalias críticas:**
   - → Sinaliza na recomendação
   - → Marca dias com margem negativa

---

## ⚠️ Detecção de Anomalias

O sistema detecta automaticamente:

- ❌ **Margem negativa:** dias onde cashback > comissão
- ⚠️ **Margem zero:** dias onde cashback == comissão
- ❌ **Nulos monetários:** campos vazios em colunas de valor
- ⚠️ **Compradores zero:** divisão por zero em ticket médio

Todas as anomalias são documentadas no HTML e CSV.

---



## 📝 Exemplo de Saída

```
================================================== 
RESUMO DA ANÁLISE
==================================================
Parceiro          : Parceiro A
Período           : 31 dias
Grupos analisados : Grupo 1, Grupo 2, Grupo 3
Recomendação      : Escalar Grupo 2
Confiança         : ALTA
Relatório         : reports/report_parceiroA.html
CSV consolidado   : reports/testes_consolidados.csv
==================================================
```

---

## 🚀 Próximos Passos

Após obter a análise:

1. **Validar com stakeholders:** compartilhar HTML com time
2. **Escalar gradualmente:** 10% → 50% → 100% (se confiança alta)
3. **Monitorar KPIs:** acompanhar margem, compradores, GMV
4. **Coletar feedback:** ajustar taxa de cashback conforme aprendizado
5. **Documentar no Sheets:** manter histórico de testes

---

## 📞 Suporte

Para issues ou dúvidas, consulte:
- `analyze.py` — documentação inline
- `src/*.py` — docstrings de cada módulo
- `reports/report_*.html` — exemplo de saída
- `templates/report_template.md` — estrutura do relatório

---

**Data:** 08/06/2026
