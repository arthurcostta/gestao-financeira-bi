# Mapa de fontes e regras: Gestão Financeira

**Projeto e versão**: Gestão-Financeira, esteira v0.1, fase 2 (Preparar dados).
**Extração**: 8 CSVs sintéticos gerados em 28/11/2026 (seed 2026, `dados/gerar_base.py`). Período jan/2025 a dez/2026, corte 2026-11-28.
**Ambiente da execução**: Power BI Desktop local, importação a partir de arquivos locais (UTF-8, vírgula, decimal ponto, datas ISO). Os dados do recorte são um **snapshot** completo, não amostra.
**Onde está o M**: nas partições dos arquivos `Gestão-Financeira.SemanticModel/definition/tables/*.tmdl` e em `definition/expressions.tmdl` (parâmetro e função).

## Fontes

| Fonte ou consulta | Objeto de origem e modo de acesso | Grão e chave | Período, data operacional e unidades | Execução |
|---|---|---|---|---|
| dim_calendario | `dados/dim_calendario.csv`, importação | 1 dia; `data` | 2025-01-01 a 2026-12-31; feriados nacionais; `periodo_status` pela data de corte | Confirmada (refresh no Desktop) |
| dim_conta | `dados/dim_conta.csv` | 1 conta; `id_conta` | R$; `saldo_inicial` em 2025-01-01 | Confirmada |
| dim_categoria | `dados/dim_categoria.csv` | 1 subcategoria; `id_categoria` | texto | Confirmada |
| dim_meta | `dados/dim_meta.csv` | 1 meta; `id_meta` | R$; datas de início e alvo | Confirmada |
| fato_lancamentos | `dados/fato_lancamentos.csv` | 1 lançamento; `id_lancamento` | R$ com sinal (entrada +, saída −); `data` = caixa ou compra; `data_competencia` = mês de referência | Confirmada |
| fato_orcamento | `dados/fato_orcamento.csv` | mês × subcategoria; (`mes_referencia`, `id_categoria`) | R$ positivo; dia 1 de cada mês | Confirmada |
| fato_investimentos | `dados/fato_investimentos.csv` | mês × conta × classe; (`mes_referencia`, `id_conta`, `classe_ativo`) | R$; até nov/2026; `saldo_final` é **posição** (não soma entre meses) | Confirmada |
| fato_aportes_meta | `dados/fato_aportes_meta.csv` | 1 aporte; (`data`, `id_meta`) | R$; inclui 4 `Previsto` | Confirmada |

Parâmetro `PastaDados` (texto, pasta dos CSVs) e função `fnLerCsv(arquivo)` leem qualquer CSV da pasta; as 8 consultas só chamam a função e tipam as colunas.

## Regras de transformação

| Regra e versão | Entrada e condição | Transformação e saída | Justificativa | Rastreio e exceções |
|---|---|---|---|---|
| R1 v1 Leitura | Qualquer CSV da pasta | `Csv.Document` com UTF-8 (65001), vírgula e aspas CSV; primeira linha vira cabeçalho | Formato fixado no README da base | Nenhuma linha descartada |
| R2 v1 Vazios | `fato_lancamentos[parcela_atual, parcelas_total, id_parcelamento, id_transferencia]`, `fato_aportes_meta[id_transferencia]` | Texto vazio vira `null` | Vazio é legítimo (compra sem parcelamento, lançamento sem transferência); evita erro de conversão em colunas numéricas | Confirmado: 36 preenchidos em parcelamento e 360 em transferência |
| R3 v1 Tipos | Todas as colunas | `Table.TransformColumnTypes` com cultura **en-US** (ponto decimal, data ISO) | O modelo é pt-BR; sem a cultura, `4000.00` seria lido errado | Diferença de total = 0,00 em todas as colunas somadas |
| R4 v1 Valores monetários | Colunas de R$ | Tipo `Currency.Type` (decimal fixo) | Soma exata em centavos, sem erro de ponto flutuante | `valor` mantém o sinal original |
| R5 v1 Sem deduplicação | Chaves de todas as tabelas | Nenhuma | Perfil: 0 chaves repetidas em 8 tabelas | Se um CSV novo trouxer repetidas, tratar antes de modelar |
| R6 v1 Sem filtro de status | `fato_lancamentos[status]`, `fato_aportes_meta[status]` | `Previsto` e `Realizado` ficam na mesma tabela | O filtro Realizado/Previsto é regra de medida (brief, regra geral 2) | 27 e 4 `Previsto`, respectivamente |
| R7 v1 Sem junções no M | Dimensões e fatos | Nenhuma junção; vínculos viram relacionamentos na fase 3 | Evita multiplicar linhas; cardinalidade testada abaixo | Ver tabela de junções |

## Junções (candidatas ao modelo)

| Junção | Chaves | Cardinalidade esperada e observada | Sem correspondência ou múltiplas | Efeito |
|---|---|---|---|---|
| lançamentos → conta | `id_conta` | N:1; 0 órfãs | 0 e 0 | Nenhum |
| lançamentos → categoria | `id_categoria` | N:1; 0 órfãs | 0 e 0 | Nenhum |
| lançamentos → calendário | `data`, `data_competencia` | N:1; 0 órfãs (ambas) | 0 e 0 | Nenhum |
| orçamento → categoria / calendário | `id_categoria`, `mes_referencia` | N:1; 0 órfãs | 0 e 0 | Nenhum |
| investimentos → conta / calendário | `id_conta`, `mes_referencia` | N:1; 0 órfãs | 0 e 0 | Nenhum |
| aportes de meta → meta / calendário | `id_meta`, `data` | N:1; 0 órfãs | 0 e 0 | Nenhum |

## Reconciliação: CSV (cálculo independente em Python) × modelo (DAX no Desktop)

| Origem | Recorte e unidade | Linhas e chaves distintas | Total aditivo | Diferença | Evidência |
|---|---|---|---|---|---|
| dim_calendario | 730 dias | 730 / 730 | n/a | 0 | Contagem DAX = CSV; mín. 01/01/2025, máx. 31/12/2026 |
| dim_conta | 7 contas | 7 / 7 | saldo inicial 3.750,00; limite 3.700,00 | 0,00 | Soma DAX = CSV |
| dim_categoria | 34 | 34 / 34 | n/a | 0 | Contagem DAX = CSV |
| dim_meta | 4 | 4 / 4 | inicial 2.700,00; alvo 18.100,00; aporte 390,00 | 0,00 | Soma DAX = CSV |
| fato_lancamentos | 1.378 lançamentos, R$ | 1.378 / 1.378 | valor 13.891,67 (líquido de transferências, entradas e saídas) | 0,00 | Soma DAX = CSV; 27 `Previsto` |
| fato_orcamento | 599, R$ | 599 / 599 | orçado 95.813,60 | 0,00 | Soma DAX = CSV |
| fato_investimentos | 78, R$ | 78 / 78 | aporte 5.450,00; rendimento 1.068,76; saldo final 114.902,31 (**soma de posições mensais, sem sentido de negócio**; só confere a carga) | 0,00 | Soma DAX = CSV; último mês 01/11/2026 |
| fato_aportes_meta | 93, R$ | 93 / 93 | 9.240,00 | 0,00 | Soma DAX = CSV; 4 `Previsto` |

Campos opcionais: `parcela_atual` e `parcelas_total` preenchidos em 36 linhas; `id_parcelamento` em 36; `id_transferencia` em 360 (as outras são vazias de verdade, conforme R2).

## Entregas para o modelo (fase 3)

- **Fatos e grãos**: `fato_lancamentos` (lançamento), `fato_orcamento` (mês × subcategoria), `fato_investimentos` (mês × conta × classe), `fato_aportes_meta` (aporte).
- **Dimensões**: `dim_calendario` (marcar como tabela de datas), `dim_conta`, `dim_categoria`, `dim_meta`.
- **O DAX deve preservar**: regra geral do brief (transferências fora de entrada e saída, estorno reduz a saída, vazio em vez de zero, padrão Realizado); `fato_investimentos[saldo_final]` e o saldo da poupança são posições (último valor do período, não soma); `fato_orcamento` e `fato_investimentos` se ligam ao calendário por `mes_referencia` (dia 1).

## Atualização e riscos

- **Testado**: refresh completo no Power BI Desktop (28/11/2026, 18:43), a partir da pasta local. Sem gateway, serviço ou fonte remota, então **atualização no Service fica pendente e fora do escopo** (a entrega é o projeto PBIP com dados importados dos CSVs, sem `.pbix`).
- **Caminho absoluto no parâmetro**: o valor de `PastaDados` era o caminho da máquina local (com o nome do usuário do Windows). **Feito na fase 6:** agora é o marcador neutro `C:\GestaoFinanceira\dados\`, conferido por busca textual (matriz A3). Repetir a busca antes do push.
- **Atualizar exige apontar a pasta**: com o marcador neutro, a atualização falha ("Não foi possível localizar uma parte do caminho") até `PastaDados` apontar para a pasta `dados/` (README, "Como abrir"). Um clone do repositório abre sem dados até essa atualização, porque o cache local (`.pbi/cache.abf`) não vai para o repositório.
