# Brief e catálogo de indicadores: Gestão Financeira

**Projeto**: Gestão-Financeira (PBIP, relatório 1920×1080, modelo pt-BR). **Fase da esteira**: 1 Planejar (v0.1). **Pedido**: projeto novo.
**Ambiente**: Power BI Desktop + Modeling MCP; visual HTML Content 2.0.0.0.
**Fonte**: 8 CSVs sintéticos em `dados/` (gerados com seed 2026; ver `dados/README-base.md`). Extração carregada: 1.378 lançamentos. Corte: **2026-11-28**.

## Público, decisões e perguntas
Público: **pessoa comum, sem formação financeira**. Cada pergunta liga a uma decisão e a uma evidência visível.

| Pergunta | Decisão que apoia | Evidência no relatório |
|---|---|---|
| Quanto entrou, saiu e sobrou? | Posso gastar mais ou preciso segurar? | 3 números da página 1 |
| Quanto eu guardo do que ganho? | Estou poupando o suficiente? | "Guardei no mês" e % |
| Onde gasto mais? | Qual categoria cortar? | Top 5 categorias |
| Estou dentro do orçamento? | Em qual categoria preciso frear? | Barra com selo "dentro/estourou" |
| Como estão os cartões? | Posso usar o cartão sem estourar o limite? | Fatura em aberto e limite livre |
| Quanto falta para cada meta? | Preciso guardar mais para chegar no prazo? | Progresso, meses restantes, selo de prazo |
| Quanto tenho guardado e quanto rendeu? | Meu dinheiro guardado está crescendo? | Total guardado e rendimento |

## Escopo, entregáveis e limites
Escopo: 4 páginas conforme o `PRD.md`. Entregáveis: modelo semântico, medidas, relatório, QA e case. Fora do escopo: MoM, YoY, YTD, médias móveis, múltiplas moedas, RLS, publicação na web.

## Regras gerais (valem para todos os indicadores)
1. **Dois eixos de tempo**: a *data* (`data`) é a data de caixa ou da compra. `data_competencia` não é usada nos indicadores v1 (só em tabela de detalhe).
2. **Status**: padrão **Realizado**. O filtro Realizado/Previsto altera todas as medidas; "Previsto" só existe após 2026-11-28.
3. **Transferências nunca são entrada nem saída** (tipo `Transferência`): saque para carteira, aportes, pagamento de fatura. Em março/2026 isso evita somar R$ 1.984,36 de movimentação interna às entradas (R$ 5.984,36 em vez de R$ 4.000,00).
4. **Compra no cartão conta como saída na data da compra**, não no pagamento da fatura.
5. **Estornos** (valor positivo em despesa) reduzem a saída da categoria; não são entrada.
6. **Sem dado = vazio, não zero.** Período sem lançamentos no recorte mostra em branco. Razão com denominador zero ou vazio mostra em branco.
7. **Período em andamento**: novembro/2026 é parcial (até 28/11) e o rótulo mostra "até 28/11". Dezembro/2026 só tem previsto.
8. **Valores**: R$, 2 casas, formato pt-BR; negativos visíveis com sinal e rótulo.

## Catálogo de indicadores

| ID | Indicador (nome na tela) | Decisão | Fonte e coluna | Grão e unidade | População e regra | Agregação | Período e corte | Filtros (preserva / remove) | Zero, ausência e exceções |
|---|---|---|---|---|---|---|---|---|---|
| I1 | **Quanto entrou** | Quanto posso gastar | `fato_lancamentos[valor]` | Lançamento, R$ | `dim_categoria[tipo]="Receita"`, status do filtro | Soma | Mês, ano ou intervalo de `data` | Preserva calendário, conta, status; ignora categoria nas dimensões de despesa | Sem lançamento: vazio |
| I2 | **Quanto saiu** | Onde corto | `valor` | Lançamento, R$ (positivo na tela) | `tipo="Despesa"`; estornos entram com sinal que reduz | −Soma | idem | Preserva calendário, conta, categoria, status | Sem lançamento: vazio; só estorno no mês: pode ser negativo |
| I3 | **Quanto sobrou** | Estou no azul ou no vermelho | I1, I2 | R$ | I1 − I2 | Diferença | idem | idem | Negativo mostra "faltou" em vermelho com rótulo. Vazio se I1 e I2 vazios |
| I4 | **Guardei no mês** (valor) e **% do que entrou** | Estou poupando o suficiente | `valor` das pernas positivas das transferências para contas de poupança e investimento | Lançamento, R$ e % | Subcategorias "Transferência para poupança" e "Aporte em investimentos", perna `valor > 0` | Soma; % = I4 ÷ I1 | idem | Preserva calendário e status; **ignora filtro de conta** (a perna positiva está na conta destino) | I1 vazio ou 0: % em branco. Não conta rendimento |
| I5 | **Orçamento gasto (%)** e selo por categoria | Qual categoria frear | Numerador I2; denominador `fato_orcamento[valor_orcado]` | Categoria × mês; % e R$ | Orçado do mês das categorias que têm linha de orçamento. Selo: "Dentro" se gasto ≤ orçado; "Estourou" se > orçado; "Sem orçamento" se gasto > 0 e sem linha | Razão entre somas (total = soma gasto ÷ soma orçado, nunca média de %) | Mês; orçado mensal inteiro mesmo em mês parcial | Preserva calendário e categoria; remove conta (orçamento não tem conta) | Orçado ausente: selo "Sem orçamento", % em branco. Gasto 0 com orçado > 0: "Dentro" |
| I6 | **Fatura em aberto** e **Limite que ainda posso usar** | Posso usar o cartão | `valor` das contas tipo "Cartão de Crédito", `limite_credito` | Conta cartão, R$ (posição, não fluxo) | Fatura em aberto = −(`saldo_inicial` + soma de todos os lançamentos Realizados da conta até a **última data do período**); limite livre = limite − fatura em aberto | Saldo acumulado até a data | Último dia do período selecionado, limitado ao corte | Preserva conta; ignora filtro de mês para trás (acumula desde o início) | Saldo ≥ 0 (cartão pago): fatura 0. Vale só em Realizado |
| I7 | **Meta**: guardado, falta, meses restantes e prazo | Preciso guardar mais | `dim_meta`, `fato_aportes_meta[valor]` | Meta, R$ e meses inteiros | **Rendimento conservador (D1)**: taxa mensal parâmetro `r` = 0,5% (padrão). Com N = meses desde `data_inicio` até o mês do período (inclusive), guardado = `valor_inicial`×(1+r)^N + Σ aporte_j×(1+r)^(N−j), aportes Realizados (o aporte do mês só rende a partir do mês seguinte). Falta = `valor_alvo` − guardado (mín. 0); progresso = guardado ÷ alvo; meses restantes = teto( ln((alvo + A/r) ÷ (guardado + A/r)) ÷ ln(1+r) ), com A = `aporte_mensal_planejado`; "Chega em" = mês de corte + meses; selo "No prazo" se chega em ≤ `data_alvo`, senão "Atrasada" | Soma ponderada e razão | Posição na data de corte (ou fim do período) | Preserva meta; ignora filtro de categoria | Falta ≤ 0: "Meta batida", meses vazio. A = 0: meses em branco. r = 0: meses = teto(falta ÷ A). Tooltip: "Inclui rendimento estimado de 0,5% ao mês; não é o rendimento real" |
| I8 | **Quanto tenho guardado** | Meu dinheiro cresce | `fato_lancamentos` (conta Poupança) + `fato_investimentos[saldo_final]` | Posição, R$ | Saldo da Poupança (inicial + lançamentos Realizados até a data) + soma de `saldo_final` das contas de investimento no mês | Soma de posições | Mês fechado; investimentos só até nov/2026 | Preserva calendário; remove categoria | **Revisado na fase 3**: posição na data de referência (fim do período limitado ao corte), igual a I6 e I7. Período que começa depois do corte (dez/2026 sozinho): vazio. Período que cruza o corte (ano de 2026): posição do corte. Ignora filtros de conta e de categoria. Exclui Conta Corrente e Carteira |
| I9 | **Quanto rendeu** | Vale a pena investir | `fato_investimentos[rendimento]` | Mês × conta × classe, R$ | Rendimento do mês e acumulado desde jan/2025 | Soma; acumulado | Mês fechado | Preserva calendário e classe | Mês sem linha: vazio |
| I10 | **Para onde foi o dinheiro**: Essencial, Lazer e desejos, Guardei, Sobrou ou faltou | Meu gasto está equilibrado | I2 por `dim_categoria[grupo]`, I4 | R$ e % do que entrou | Essencial = grupo Necessidades; Lazer e desejos = grupo Desejos; Guardei = I4; Sobrou ou faltou = I1 − I2 − I4 | Soma e % de I1 | Mês, ano | idem I2 | I1 vazio: % em branco. Resultado negativo = "Faltou: saiu do saldo da conta" |
| I11 | **Gasto fixo × variável** | O que dá para mudar | I2 por `dim_categoria[natureza]` | R$ e % do que saiu | Fixa e Variável | Soma | Mês, ano | idem I2 | I2 vazio: % em branco |
| I12 | **Onde mais gastei** | Qual categoria cortar | I2 por `dim_categoria[categoria]` | Categoria, R$ e % do que saiu | Top 5 categorias do período; as demais agrupadas em "Outras" | Soma, ranking | Mês, ano | idem I2 | Empate: ordem alfabética |
| I13 | **Mês a mês**: entrou e saiu | Estou melhorando | I1, I2 | Mês, R$ | Uma barra de entrou e uma de saiu por mês | Soma | Jan/2025 a nov/2026 realizado; dez/2026 só em modo Previsto | Preserva conta e categoria | Mês sem dado: sem barra |
| I14 | **Ainda previsto até o fim do ano** | O que ainda vem | I1, I2, I4 com status Previsto | R$ | Lançamentos `Previsto` de dez/2026 | Soma | Após 2026-11-28 | Preserva conta | Sem previsto: vazio |

## Premissas reversíveis
- P1. Percentual de orçamento usa apenas categorias que têm orçamento no mês; gasto sem orçamento aparece à parte com o selo "Sem orçamento". *Impacto atual: zero* (nenhum gasto sem orçamento nos meses checados).
- P2. Sobrou ou faltou (I10) pode ser negativo e mostra "Faltou: saiu do saldo da conta". Em março/2026 o valor é −R$ 281,54 (guardei R$ 440,00 com apenas R$ 158,46 de sobra no mês).
- P3. Fatura em aberto é saldo acumulado, não a fatura do mês. Rótulo na tela: "Ainda não paguei" para evitar confusão.
- P4. Nomes de categoria na tela usam `categoria` (11 grupos), com detalhe por subcategoria no tooltip.
- P5. "Quanto tenho guardado" (I8) usa os **saldos reais**; o progresso das metas (I7) usa **estimativa conservadora**. Os dois números diferem de propósito (ex.: renda fixa real R$ 6.897,59 contra Reserva R$ 6.544,41) e o tooltip explica a diferença.

## Decisões fechadas (28/11/2026)
| ID | Decisão | Escolha e impacto |
|---|---|---|
| D1 | A meta conta o rendimento? | **Sim, de forma conservadora**: usa uma taxa estimada de **0,5% ao mês** (≈ 6,2% ao ano), abaixo da taxa real média da base (0,85% ao mês na renda fixa). Alternativas descartadas: só aportes (Reserva 61,0%) e saldo real (Reserva 69,0%). Com a taxa conservadora a Reserva fica em 65,4%. O rendimento real continua em I9 e em I8. A taxa vira um parâmetro editável. |
| D2 | Mês de abertura | **Nov/2026 "até 28/11"**, rotulado como mês em andamento. |
| D3 | Prazos das metas | **Ajustados 2 prazos no gerador** (Notebook para 30/09/2027; Curso para 30/06/2028), sem mudar entrou, saiu nem saldos. Resultado: 3 metas "No prazo" e a Reserva "Atrasada" (2 meses). Dados continuam sintéticos; o README da base registra o ajuste. |

## Decisões em aberto
Nenhuma que mude número. Pendências menores: nomes finais dos indicadores na tela (revisão do autor) e fonte tipográfica (testada na fase 4).

## Dependências
- Modelo precisa de calendário com data de corte e de uma dimensão de "Status" (Realizado/Previsto).
- `fato_orcamento` e `fato_investimentos` ligam ao calendário por `mes_referencia` (dia 1).
- Investimentos só existem até nov/2026: I8 e I9 ficam vazios em dezembro.
- Visual HTML Content registrado como visual público no `report.json`; confirmar disponibilidade na entrega (fase 6).

## Critérios de aceite
Referência independente: cálculo em Python direto dos CSVs (sem passar pelo Power BI), em centavos. Cada cenário abaixo vira uma linha da matriz de QA (fase 5).

| ID | Indicador | Entrada e filtro | Resultado esperado |
|---|---|---|---|
| A01 | I1 a I4 | Mar/2026, Realizado, todas as contas | Entrou 4.000,00; saiu 3.841,54; sobrou 158,46; guardei 440,00 = 11,00% |
| A02 | I1 a I3, I5 | Jan/2026, Realizado | Sobrou −710,45 ("faltou"); Viagem estourou: 695,50 contra 650,00 |
| A03 | I1 a I4 | Nov/2026 (parcial, até 28/11), Realizado | Entrou 6.000,00; saiu 4.242,78; sobrou 1.757,22; guardei 440,00 = 7,33% |
| A04 | I1 a I4, I14 | Dez/2026, Realizado | Tudo vazio (não 0); % guardei vazio. Com Previsto: entrou 6.000,00; saiu 2.087,26; guardei 440,00 |
| A05 | I1 a I4 | Ano 2025 Realizado / Ano 2026 Realizado | 2025: 52.620,00; 45.576,38; 7.043,62; 4.860,00 = 9,24%. 2026: 47.720,00; 44.784,69; 2.935,31; 4.840,00 = 10,14% |
| A06 | Regra 3 | Mar/2026, todas as contas | Entrou continua 4.000,00; pernas de transferência (1.984,36) não entram |
| A07 | I5 | Mar/2026 | Orçado 3.965,90; gasto 3.841,54 = 96,9%. Alimentação estourou (1.188,02 de 1.120,00); Moradia dentro (1.621,44 de 1.670,00); Presentes 0,00 dentro |
| A08 | I5 | Nov/2026 | Orçado 4.255,90; gasto 4.242,78 = 99,7%. Moradia estourou (1.744,11 de 1.660,00) |
| A09 | I6 | Cartão A em 31/03/2026 e 28/11/2026; Cartão B em 28/11/2026 | A: 875,21 / 1.624,79 e 1.184,06 / 1.315,94. B: 400,36 / 799,64 |
| A10 | I7 | Metas na data de corte (r = 0,5%) | Reserva 6.544,41 de 10.000,00 (65,4%), 15 meses, chega 02/2028, **Atrasada**; Viagem 2.617,76 (74,8%), 10 meses, 09/2027, No prazo; Notebook 2.374,66 (79,2%), 8 meses, 07/2027, No prazo; Curso 839,16 (52,4%), 17 meses, 04/2028, No prazo. Tolerância 0,01 (a fórmula fechada não arredonda mês a mês; a simulação mês a mês dá os mesmos meses restantes) |
| A18 | I7 | r = 0 (parâmetro) | Reserva 6.100,00 (61,0%), 20 meses; Viagem 2.440,00, 14; Notebook 2.210,00, 12; Curso 800,00, 20 |
| A11 | I8, I9 | Nov/2026 e Mar/2026 | Nov: poupança 5.450,00 + investimentos 8.318,76 = 13.768,76; rendeu 21,66 no mês e 1.068,76 acumulado. Mar: 3.930,00 + 5.809,42 = 9.739,42; rendeu 89,01 e 559,42 |
| A12 | I10 | Mar/2026 e Nov/2026 | Mar: Essencial 3.043,59 (76,1%), Lazer 797,95 (19,9%), Guardei 440,00 (11,0%), Faltou 281,54 (−7,0%). Nov: 3.260,25 (54,3%), 982,53 (16,4%), 440,00 (7,3%), Sobrou 1.317,22 (22,0%) |
| A13 | I11 | Mar/2026 e Nov/2026 | Mar: Fixo 1.850,90 (48,2%) e Variável 1.990,64 (51,8%). Nov: 1.850,90 (43,6%) e 2.391,88 (56,4%) |
| A14 | I12 | Mar/2026 | Moradia 1.621,44 (42,2%); Alimentação 1.188,02 (30,9%); Transporte 251,82; Lazer 193,37; Comunicação 163,00 |
| A15 | Filtro Conta | Mar/2026, Conta Corrente A | Entrou 4.000,00; saiu 2.595,32 (só o que saiu da corrente). Cartão A: saiu 875,21 |
| A16 | Estornos | Fev/2026, subcategoria Supermercado, Realizado | Compras 687,49 − estorno 22,30 = saiu 665,19 (regra 5); o estorno não aparece em "entrou" |
| A17a | Filtro de categoria (modelo) | Mar/2026, categoria Moradia | Saiu = 1.621,44; entrou fica **vazio** no modelo (os lançamentos de salário não são de Moradia); sem filtro volta a 3.841,54 |
| A17b | Interação no relatório | Mar/2026, clicar em "Moradia" no ranking da página 1 | Saiu passa para 1.621,44 e o ranking destaca Moradia; os números de **entrou** e **guardei** continuam 4.000,00 e 440,00 porque o ranking não os filtra (interação desligada); limpar o filtro volta a 3.841,54 |

Total: 19 cenários (A17 foi dividido em A17a e A17b). Situação: ver "Implementação no modelo" abaixo. Nenhum depende de decisão em aberto.

## Implementação no modelo (fase 3, 28/11/2026)

**Modelo**: Power BI Desktop com o PBIP, conexão do MCP de modelagem, salvo em TMDL. 8 tabelas importadas, 3 de apoio (`dim_status`, `param_taxa_rendimento`, `Medidas`), 10 relacionamentos de dimensão para fato em sentido único (o de `data_competencia` está inativo), `dim_calendario` marcada como tabela de datas, 48 medidas na tabela `Medidas` (pastas `0 Apoio` a `7 Previsto`), sendo 2 auxiliares acrescentadas na revisão.

| Indicador | Medidas principais |
|---|---|
| I1 a I3 | `Quanto entrou`, `Quanto saiu`, `Quanto sobrou` |
| I4 | `Guardei no mês`, `% do que entrou que guardei` |
| I5 | `Orçamento do mês`, `Gasto com orçamento`, `Gasto sem orçamento`, `Orçamento gasto (%)`, `Desvio do orçamento`, `Selo do orçamento` |
| I6 | `Fatura em aberto`, `Limite do cartão`, `Limite que ainda posso usar` |
| I7 | `Guardado na meta`, `Alvo da meta`, `Meta: progresso (%)`, `Meta: falta`, `Meta: meses restantes`, `Meta: chega em`, `Meta: selo de prazo` |
| I8 e I9 | `Quanto tenho guardado`, `Quanto rendeu no período`, `Quanto rendeu (acumulado)` |
| I10 e I11 | `Essencial`, `Lazer e desejos`, `Sobrou ou faltou` (e rótulo e percentuais), `Gasto fixo`, `Gasto variável` (e percentuais) |
| I12 e I13 | `% do que saiu` por categoria e `Quanto entrou` e `Quanto saiu` por mês |
| I14 | `Ainda previsto: vai entrar`, `vai sair`, `vou guardar` |
| Apoio (ocultas) | `Status em uso`, `Data de corte`, `Fim do período`, `Data de referência`, `Taxa de rendimento mensal`; `Aviso de período parcial` fica visível |

**Decisões de implementação**
- Medidas não podem usar outra medida dentro de um filtro de `CALCULATE`; o status é guardado em variável antes (ver lição L-009).
- Filtro Realizado/Previsto: tabela desconectada `dim_status`; sem seleção, o padrão é Realizado. Ideal: seleção única.
- Taxa conservadora: tabela `param_taxa_rendimento` (0,0% a 1,0%); sem seleção, vale 0,5% ao mês.
- Posições (I6, I7, I8, I9 acumulado): usam a data de referência (fim do período, limitado ao corte); ficam vazias quando o período começa depois do corte; ignoram filtros que não se aplicam a elas (categoria; conta, no caso de I8).
- Orçamento (I5): o lado do gasto ignora o filtro de conta (o orçamento não é por conta) e o "tem orçamento" é conferido por mês × subcategoria.
- `Quanto rendeu no período` fica vazio em dez/2026 (não há investimento nesse mês).
- Visão de um ano inteiro de 2026: o orçado inclui dezembro (R$ 49.590,80) e o gasto vai só até o corte (R$ 44.784,69). O relatório trabalha por mês; se uma tela anual for criada, rotular "orçado do ano inteiro".

**Revisão de contexto de filtro (Opus, 28/11/2026)**

| ID | Gravidade | Achado (reproduzido no motor) | Correção | Reteste |
|---|---|---|---|---|
| F4 | Alta | `Fatura em aberto` e `Quanto tenho guardado` reagiam a filtro de categoria: fatura do Cartão A com "Alimentação" = 12.967,90 (certo: 1.184,06); guardado com "Moradia" = 9.518,76 (certo: 13.768,76) | `REMOVEFILTERS(dim_categoria)` no movimento das duas | Aprovado: 1.184,06 e 13.768,76 |
| F7 | Média | Orçamento com filtro de conta comparava gasto de uma conta com o orçamento inteiro (Cartão A: 22,1%; selo de Alimentação "Dentro") | Nova medida `Saiu (todas as contas)` usada no orçamento | Aprovado: 96,9% e "Estourou" |
| F6 | Média | `Quanto sobrou` com categoria de despesa selecionada mostrava −1.621,44 (falso "faltou") | Vazio quando o filtro exclui as entradas | Aprovado: vazio com Moradia; 4.000,00 com Renda |
| F9 | Média | Em série mensal, dez/2026 repetia os saldos de nov/2026 (guardado, metas, fatura, rendimento acumulado) | Nova medida `Período com dados realizados`; posições vazias para períodos só no futuro | Aprovado: dez vazio; ano 2026 = 13.768,76 |
| F1 | Baixa (sem impacto hoje) | "Tem orçamento" era conferido no período inteiro; num ano, gasto de mês sem orçamento contaria como "com orçamento" | Iteração por mês × subcategoria | Aprovado: ano 2026 sem orçamento = 0 |
| F2 | Baixa | Selo e desvio usavam o gasto total; o % usava só o gasto com orçamento | Selo e desvio passam a usar o gasto com orçamento | Aprovado (A07, A08) |
| F3 | Baixa | Saldo dos dois cartões somado antes do `MAX(0)`: um cartão com crédito esconderia a dívida do outro | Cálculo cartão por cartão | Aprovado (A09) |
| F5 | Baixa | `ROUNDUP` de um valor como 15,0000000001 daria 16 meses | Folga de 0,000001 antes de arredondar | Aprovado (A10, A18) |
| F11 | Média (relatório) | Com filtro de conta, "para onde foi o dinheiro" mistura entrada da corrente com saída só daquela conta (964,68) | Recomendação para a fase 4: filtro de conta só na página Fluxo de caixa e nos cartões; não sincronizar nas páginas 1, 3 e 4 | Pendente (fase 4) |

Outras recomendações para a fase 4: filtro Realizado/Previsto em seleção única; desligar o recurso automático de data/hora do arquivo (hoje não há tabelas automáticas, mas a anotação está ligada); configurar o ranking de categorias para não filtrar os cartões de entrou e guardei (A17b).
Regressão após as correções: A01 a A18 aprovados de novo, sem diferença.

**Verificação no motor (DAX no Desktop × Python independente)**

| Cenário | Resultado | Observação |
|---|---|---|
| A01 a A05 | Aprovado no modelo | Diferença 0,00 em todos os valores; A04a vazio em vez de 0 |
| A06 | Aprovado no modelo | Entrou 4.000,00; transferências ficam de fora |
| A07, A08, A02 | Aprovado no modelo | Totais, percentuais e selos por categoria iguais à referência |
| A09 | Aprovado no modelo | Cartão A e B nos três recortes; conta sem cartão = vazio |
| A10 | Aprovado no modelo | Dentro de 0,01; meses e prazos iguais à referência |
| A11 | Aprovado no modelo | Valores de nov e mar iguais; dez/2026 sozinho fica vazio; ano 2026 mostra a posição do corte |
| A12 a A14 | Aprovado no modelo | Valores e percentuais iguais |
| A15, A16 | Aprovado no modelo | Filtro de conta e estorno corretos |
| A17a | Aprovado no modelo | Entrou vazio sob filtro de despesa, como esperado |
| A17b | **Pendente** | Depende da interação entre visuais (fases 4 e 5) |
| A18 | Aprovado no modelo | Taxa 0%: valores e meses iguais à referência |

Escopo executado: DAX sobre o modelo carregado no Desktop (refresh de 28/11/2026 18:43). **Não** testado: renderização, interação entre visuais, segurança (não há RLS). Para repetir os testes: consultas em `EVALUATE ROW(...)` com `CALCULATE([medida], dim_calendario[ano_mes] = "AAAA-MM")`, comparadas com o script de referência independente.

## Próximo passo
Fase 4 (`powerbi-construir-relatorio`): tema escuro, componentes HTML, quatro páginas e interações. A revisão de contexto por Opus foi feita (tabela acima); levar F11 e as recomendações para o mapa de páginas.
