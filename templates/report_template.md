# Template de Análise de Teste A/B — Análise Executiva

Este template documenta a estrutura esperada do relatório HTML gerado para cada teste.

---

## 📊 SEÇÃO 1: RESUMO EXECUTIVO

### Objetivo
Oferecer visão geral imediata do teste para gestor.

### Conteúdo
- **Narrativa:** Análise contextualizada (1-2 parágrafos)
  - Descrição do cenário do teste
  - Grupos comparados e período
  - Métrica primária (Margem Líquida)

### Exemplo
```
Este teste comparou 3 variantes de cashback para o Parceiro A, 
executado entre 1-31 de janeiro (31 dias). 

Grupo 1 (baseline) oferecia 1,5% de cashback, Grupo 2 testou 2,0% 
e Grupo 3 testou 2,5%. O objetivo era maximizar o volume de compradores 
mantendo a margem de negócio da plataforma.

Os resultados mostram que Grupo 2 (2,0%) oferece o melhor equilíbrio 
entre volume e margem, com diferença estatisticamente significante.
```

---

## 📈 SEÇÃO 2: MÉTRICAS POR GRUPO (Período Completo)

### Objetivo
Comparação lado-a-lado de todas as métricas agregadas.

### Tabela esperada

| Grupo | Compradores | GMV Total | Comissão | Cashback | Margem Líq. | Margem % |
|-------|-------------|-----------|----------|----------|------------|----------|
| **Grupo 1** | 12.450 | R$ 425.300 | R$ 64.200 | R$ 16.050 | R$ 48.150 | **74,9%** |
| **Grupo 2** | 13.890 | R$ 478.100 | R$ 71.650 | R$ 21.545 | R$ 50.105 | **69,9%** |
| **Grupo 3** | 12.100 | R$ 398.200 | R$ 59.730 | R$ 23.950 | R$ 35.780 | **59,9%** |

### Colunas
- **Compradores Total:** usuários únicos que compraram
- **GMV Total:** valor total de vendas
- **Comissão:** receita da plataforma
- **Cashback:** custo com usuários
- **Margem Líquida:** comissão − cashback
- **Margem %:** margem / comissão (métrica primária)
- **Cashback/GMV:** custo relativo ao volume
- **GMV/Comprador:** ticket médio

---

## 📊 SEÇÃO 3: ANÁLISE ESTATÍSTICA

### Objetivo
Determinar se diferenças observadas são reais (não apenas ruído).

### Teste executado
- **Tipo:** Wilcoxon signed-rank (margem diária)
- **Nível de significância:** α = 0.05
- **Effect size:** Cohen's d

### Tabela esperada

| Comparação | Margem Média | P-Value | Significante | Conclusão |
|------------|-------------|---------|-------------|-----------|
| Grupo 1 vs Grupo 2 | R$ 1.550 vs R$ 1.617 | 0.0234 | ✅ Sim | Grupo 2 melhor |
| Grupo 2 vs Grupo 3 | R$ 1.617 vs R$ 1.179 | 0.0001 | ✅ Sim | Grupo 2 melhor |
| Grupo 1 vs Grupo 3 | R$ 1.550 vs R$ 1.179 | 0.0567 | ❌ Não | Diferença marginal |

### Interpretação
- **P-value < 0.05:** diferença é estatisticamente significante
- **P-value ≥ 0.05:** diferença pode ser apenas ruído
- **Cohen's d:** tamanho do efeito (0.2=pequeno, 0.5=médio, 0.8=grande)

---

## 🎯 SEÇÃO 4: RECOMENDAÇÃO FINAL

### Objetivo
Responder diretamente: "Qual variante devemos escalar?"

### Box de Recomendação (destaque visual)

```
🎯 RECOMENDAÇÃO EXECUTIVA

Escalar: GRUPO 2 (2,0% cashback)

Motivo: Grupo 2 apresenta margem 4,3% superior ao baseline 
(Grupo 1), com diferença estatisticamente significante (p=0.023).

Impacto: +13 mil compradores vs baseline, +R$ 2 mil em margem diária.

Nível de confiança: ALTA (diferença significante, effect size médio)
```

### Componentes
- **Variante recomendada:** qual grupo escalar
- **Métrica primária:** margem % em destaque
- **Números:** impacto em compradores e receita
- **Confiança:** alta/média/baixa baseado em p-value

---

## ⚠️ SEÇÃO 5: ANOMALIAS DETECTADAS (se houver)

### Objetivo
Sinalizar problemas de qualidade nos dados ou operacional.

### Exemplos de anomalias

**Margem Negativa (Crítica)**
```
❌ Data: 2025-01-12, Grupo 3
   Comissão: R$ 1.850 < Cashback: R$ 2.100
   Margem: -R$ 250

Ação: Revisar configuração de cashback neste dia.
```

**Margem Zero (Atenção)**
```
⚠️ Data: 2025-01-20, Grupo 2
   Comissão: R$ 2.340 = Cashback: R$ 2.340
   Margem: R$ 0 (break-even)

Ação: Operação sem lucro neste dia. Verificar causa.
```

**Valores Nulos (Atenção)**
```
⚠️ Coluna "cashback": 3 valores faltantes
   Grupos afetados: Grupo 1 (2 dias), Grupo 3 (1 dia)

Ação: Análise pode estar subestimada. Preencher dados faltantes.
```

---

## 📋 SEÇÃO 6: PRÓXIMOS PASSOS (AÇÃO)

### Estrutura sugerida
- **Próximo passo imediato:** o que fazer agora (escalar, pausar, ajustar)
- **Risco principal a monitorar:** métrica crítica pós-escala
- **Oportunidade não explorada:** variação adicional a testar

### Exemplo
```
PRÓXIMOS PASSOS

✅ Ação Imediata
   → Escalar Grupo 2 (2,0% cashback) para 50% do tráfego
   → Manter Grupos 1 e 3 em 25% cada como controle
   → Timeline: começar segunda-feira

⚠️ Risco Principal
   → Monitorar GMV/comprador (ticket médio)
   → Limite de alerta: queda > 5% vs baseline
   → Revisar diariamente nos primeiros 7 dias

💡 Oportunidade
   → Testar 1,8% vs 2,0% em segundo momento
   → Grupo 3 merece revisão (cashback > 2,5%?)
```

---

## 📐 Design do Relatório HTML

### Estilos aplicados
- **Cor primária:** #1f2937 (cinza-escuro)
- **Cor secundária:** #6366f1 (índigo)
- **Sucesso:** #10b981 (verde)
- **Aviso:** #f59e0b (amarelo)
- **Perigo:** #ef4444 (vermelho)

### Componentes visuais
- **Header com gradiente:** título + metadados
- **Cards de métrica:** valores-chave destacados
- **Tabelas interativas:** hover effects
- **Badges:** significância estatística
- **Boxes coloridas:** recomendação, avisos

### Footer
```
Relatório gerado automaticamente pelo sistema de análise A/B
Gerado em: 15/01/2025 às 14:35:22
```

---

## 💾 CSV Consolidado (testes_consolidados.csv)

Cada linha representa um teste analisado.

### Exemplo
```csv
data_analise,parceiro,periodo,grupos_testados,variante_vencedora,margem_pct_vencedor,confianca_estatistica,decisao,anomalias
"2025-01-15 14:30","Parceiro A","2025-01-01 a 2025-01-31 (31 dias)","Grupo 1, Grupo 2, Grupo 3","Grupo 2","69.9%","alta","Escalar Grupo 2","nenhuma"
"2025-02-10 10:15","Parceiro B","2025-02-01 a 2025-02-28 (28 dias)","Grupo 1, Grupo 2","Grupo 2","71.5%","alta","Escalar Grupo 2","margem_negativa em 2 dias"
```

---

## 🔍 Checklist para Validação

Antes de apresentar o relatório:

- [ ] Todas as 3 seções presentes (métricas, estatística, recomendação)
- [ ] P-values calculados corretamente (Wilcoxon signed-rank)
- [ ] Anomalias detectadas e listadas
- [ ] Recomendação é clara e acionável
- [ ] HTML renderiza sem erros
- [ ] CSV foi atualizado com novo teste
- [ ] Timestamp está correto

---

## 📖 Referências

- **Margem Líquida:** métrica primária (Comissão − Cashback)
- **Significância:** p-value < 0.05 é o padrão em testes A/B
- **Effect Size:** Cohen's d indica relevância prática (não apenas estatística)
- **Anomalias:** documentar sempre, mesmo que não impeçam a decisão

---

**Template versão:** 1.0  
**Última atualização:** Junho 2025
