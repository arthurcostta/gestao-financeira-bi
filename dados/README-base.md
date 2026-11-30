# Base de dados: Gestão Financeira Pessoal (dados sintéticos)

> **Dados 100% fictícios, gerados para demonstração.** Persona genérica, sem nomes, instituições ou valores reais.
> Gerados por [gerar_base.py](gerar_base.py) (Python, só biblioteca padrão, seed fixa `2026`). Rodar de novo gera arquivos idênticos.

## Persona e período
- Renda líquida fixa de **R$ 4.000/mês** (salário no dia 5, ajustado para dia útil), renda extra ocasional (R$ 100 a 400, ~35% dos meses), 13º em duas parcelas (nov e dez) e adicional de férias em jul/2026.
- Período: **jan/2025 a dez/2026**. "Hoje" da base = **2026-11-28**. Até essa data, lançamentos são `Realizado`; depois, `Previsto` (apenas itens agendados: contas fixas, parcelas, aportes, 13º, fatura). Gastos variáveis não existem após o corte.
- Poupança média ≈ 9,7% da renda (aportes em metas e investimentos).
- Metas: os `data_alvo` de "Notebook novo" (30/09/2027) e "Curso de especialização" (30/06/2028) foram ajustados em 28/11/2026 para a demonstração mostrar metas no prazo e atrasadas. A mudança afeta só `dim_meta.csv`; nenhum lançamento, orçamento ou saldo mudou.

## Arquivos e volumes
| Arquivo | Linhas | Grão |
|---|---|---|
| dim_calendario.csv | 730 | 1 dia (2025-01-01 a 2026-12-31) |
| dim_conta.csv | 7 | 1 conta |
| dim_categoria.csv | 34 | 1 subcategoria |
| dim_meta.csv | 4 | 1 meta |
| fato_lancamentos.csv | 1.378 | 1 lançamento (cada transferência tem 2 linhas) |
| fato_orcamento.csv | 599 | mês × subcategoria de despesa (valor > 0) |
| fato_investimentos.csv | 78 | mês × conta × classe de ativo (jan/2025 a nov/2026) |
| fato_aportes_meta.csv | 93 | 1 aporte mensal por meta |

Formato: CSV UTF-8, separador vírgula, decimal com **ponto**, datas ISO `AAAA-MM-DD`. No Power Query, tipar números e datas com cultura `en-US` (o modelo é pt-BR).

## Dicionário
**dim_calendario**: `data` (chave), `ano`, `trimestre`, `trimestre_nome`, `mes`, `nome_mes`, `nome_mes_curto`, `ano_mes` (AAAA-MM), `ano_mes_ordem` (AAAAMM), `inicio_mes`, `dia`, `dia_semana`, `dia_semana_num` (1=segunda), `dia_util` (1/0, considera feriados nacionais), `fim_de_mes` (1/0), `periodo_status` (Realizado/Futuro).

**dim_conta**: `id_conta` (chave), `nome_conta`, `tipo_conta` (Conta Corrente, Poupança, Cartão de Crédito, Dinheiro, Investimento), `instituicao` (genérica), `saldo_inicial` (em 2025-01-01), `limite_credito`.

**dim_categoria**: `id_categoria` (chave), `categoria`, `subcategoria`, `tipo` (Receita / Despesa / Transferência), `grupo` (Receita, Necessidades, Desejos, Poupança, Neutro; base para a regra 50-30-20), `natureza` (Fixa / Variável).

**dim_meta**: `id_meta` (chave), `nome_meta`, `valor_inicial`, `valor_alvo`, `data_inicio`, `data_alvo`, `id_conta_destino`, `aporte_mensal_planejado`.

**fato_lancamentos**: `id_lancamento` (chave), `data` (data de caixa/compra), `data_competencia` (1º dia do mês de referência; para energia e água é o mês de consumo, anterior ao pagamento), `id_conta`, `id_categoria`, `descricao`, `valor` (receita e entradas **+**, despesa e saídas **−**), `forma_pagamento`, `status` (Realizado/Previsto), `parcela_atual`, `parcelas_total`, `id_parcelamento` (PC-xxx), `id_transferencia` (TR-xxxx; só nas transferências, duas pernas).

**fato_orcamento**: `mes_referencia` (1º dia do mês), `id_categoria`, `valor_orcado` (positivo).

**fato_investimentos**: `mes_referencia`, `id_conta`, `classe_ativo` (Renda fixa, Ações, FIIs, Cripto), `saldo_inicial`, `aporte`, `rendimento`, `saldo_final`. Cripto começa em mar/2026.

**fato_aportes_meta**: `data`, `id_meta`, `valor`, `status`, `id_transferencia`.

## Relacionamentos sugeridos (estrela)
- `dim_calendario[data]` 1:N `fato_lancamentos[data]` (ativo); `data_competencia` como relacionamento inativo, se necessário.
- `dim_calendario[data]` 1:N `fato_orcamento[mes_referencia]` e `fato_investimentos[mes_referencia]` (valores sempre no dia 1 de cada mês).
- `dim_conta[id_conta]` → `fato_lancamentos[id_conta]` e `fato_investimentos[id_conta]`.
- `dim_categoria[id_categoria]` → `fato_lancamentos[id_categoria]` e `fato_orcamento[id_categoria]`.
- `dim_meta[id_meta]` → `fato_aportes_meta[id_meta]`.

## Armadilhas intencionais (para ETL e QA)
1. **Transferências**: saque para carteira, aportes em poupança/investimentos e pagamento de fatura têm duas linhas que se anulam (mesmo `id_transferencia`). Não são receita nem despesa; filtrar `tipo = Transferência` em receitas/despesas.
2. **Cartão de crédito**: a compra entra na conta do cartão (saldo negativo = fatura em aberto); o caixa só sai da corrente no "Pagamento de fatura" (dia 10, Cartão A; dia 12, Cartão B). Somar compras **e** pagamento de fatura duplicaria a despesa se a categoria Transferências não for excluída.
3. **Compras parceladas**: 1 linha por parcela, na própria data (`parcela_atual`/`parcelas_total`). Parcelas além de dez/2026 não existem (a base termina no calendário), então `parcela_atual` nunca chega ao total em PC-006 (Tablet, 10x).
4. **Estornos/reembolsos**: 6 lançamentos de valor **positivo** em categorias de despesa, descritos como "Estorno..." ou "Reembolso...".
5. **Realizado × Previsto**: 27 lançamentos de dez/2026 (contas fixas, parcelas, aportes, 2ª parcela do 13º e fatura) misturados na mesma tabela; filtrar por `status`.
6. **Descrições com grafias diferentes** ("Supermercado Bairro" / "SUPERMERC BAIRRO", "Delivery App - Pedido" / "DELIVERY APP*PEDIDO") para limpeza opcional.
7. **Competência ≠ data**: contas de consumo (energia, água) têm competência no mês anterior; em jan/2025 a competência é limitada a 2025-01-01 (início da base).
8. **Investimentos** cobrem só jan/2025 a nov/2026 (meses fechados); os aportes previstos de dez/2026 aparecem apenas em fato_lancamentos. A fatura de dez/2026 (vence em jan/2027) não existe.

## Verificações executadas
- Duas execuções do script geram arquivos idênticos (hash SHA-256 igual).
- Chaves únicas e sem nulos; todas as FKs existem nas dimensões; datas dentro de 2025-01-01 a 2026-12-31; `status` coerente com a data de corte.
- Todas as 180 transferências somam zero.
- Saldo da corrente nunca negativo (mínimo ≈ R$ 12); carteira e investimentos nunca negativos; cartões dentro do limite.
- `fato_investimentos` encadeado (`saldo_final` = inicial + aporte + rendimento e igual ao `saldo_inicial` do mês seguinte); aportes = transferências realizadas; `fato_aportes_meta` casa com as transferências.
- Varredura de privacidade nos arquivos gerados (nomes, e-mail, bancos e marcas reais): sem ocorrências.
