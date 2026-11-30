# PRD: Dashboard Gestão Financeira

Status: **aprovado em 28/11/2026**; mudanças da fase 4 (no fim deste arquivo) aguardam confirmação

## Problema e público
Pessoas comuns, sem formação em finanças, que querem saber para onde o dinheiro está indo e se estão no caminho das suas metas. O dashboard também serve como case de portfólio de BI. Público: **leigo**.

## Perguntas que o dashboard responde
1. Quanto entrou, quanto saiu e quanto sobrou neste mês?
2. Quanto do que ganho eu estou guardando?
3. Onde estou gastando mais?
4. Estou dentro ou estourei o orçamento de cada categoria?
5. Como estão a fatura e o limite dos cartões?
6. Quanto falta para cada meta e em quanto tempo eu chego lá?
7. Quanto eu tenho guardado e quanto isso rendeu?

## Escopo
Quatro páginas:
1. **Visão geral**: entrou, saiu, sobrou, % guardado, evolução mensal, onde mais gastei, aviso de orçamento.
2. **Fluxo de caixa**: entradas e saídas por mês, fixo e variável, fatura e limite dos cartões, o que ainda está previsto em dezembro.
3. **Orçamento × Realizado**: uma barra por categoria com o orçado marcado e o selo "dentro" ou "estourou".
4. **Metas e Patrimônio**: progresso e prazo de cada meta, quanto está guardado e quanto rendeu.

Filtros comuns: mês e ano, conta, realizado ou previsto. Detalhe por tooltip e drillthrough para o extrato.

## Fora do escopo
Comparações MoM, YoY e YTD, médias móveis, projeções estatísticas, múltiplas moedas, segurança por usuário (RLS), publicação na web.

## Regras de negócio iniciais
- Transferências entre contas não contam como entrada nem saída.
- Estornos reduzem a saída da categoria.
- `Previsto` fica separado de `Realizado` pela data de corte 2026-11-28.
- Denominador zero aparece em branco, não como 0%.
- Valores em reais, formato pt-BR.

## Design
Tema escuro estilo fintech, verde para entrada e dentro do orçamento, rosa para saída e estourou, sempre com rótulo. Visuais HTML/SVG pelo visual HTML Content. Canvas 1920×1080. **Revisado na fase 4:** layout com menu lateral, anéis de progresso e animações em CSS, a partir de uma referência visual trazida pelo usuário (ver `docs/mapa-paginas-interacoes.md`).

## Critérios de sucesso
- Todo número de destaque bate com o cálculo independente em Python (diferença zero em centavos).
- Matriz de QA sem cenário reprovado; pendências declaradas.
- Filtros e pop-ups ao passar o mouse testados no Desktop com antes e depois registrados. O drillthrough foi retirado do critério pelo usuário em 29/11/2026.
- Capturas das quatro páginas e um GIF de navegação para o case.
- Nenhum dado identificável no projeto.

## Decisões em aberto
- Tipografia: confirmar se o HTML Content carrega fontes externas; senão, usar fonte do sistema.
- Nomes finais dos indicadores em linguagem simples (fechados na fase 1).

## Mudanças da fase 4 (aguardam confirmação)
- **Visual:** layout v1 (cartões simples) substituído por layout inspirado na referência do usuário, com animações (anéis, linhas, barras, contagem de números). A animação recomeça a cada filtro.
- **Filtros:** o filtro "realizado ou previsto" foi omitido. O relatório mostra o realizado e o bloco "Ainda previsto" cobre dezembro. Conta só na página 2.
- **Ranking de gastos:** mostra as 11 categorias, não um Top 5.
- **Detalhe:** o extrato é uma tabela na página 2 (filtrada por mês e conta). **Não há página de drillthrough.** O tooltip personalizado foi resolvido por decisão do usuário em 29/11/2026: em vez de uma página de tooltip, cada visual mostra um **pop-up ao passar o mouse** com os números do ponto (por exemplo, quanto entrou e quanto saiu em cada mês do gráfico). Implementado em CSS dentro do visual HTML Content; ver `docs/mapa-paginas-interacoes.md`. **Drillthrough retirado do critério de sucesso por decisão do usuário (29/11/2026): "aceito tirar o drillthrough".**
- **Visuais:** onde o usuário liberou outras linguagens, foi mantido CSS em HTML Content. JavaScript não roda no visual; um visual personalizado em TypeScript ficou como opção futura.
- **Filtros em painel lateral:** os filtros saíram da barra superior e foram para um painel aberto pelo botão "Filtros" (técnica de indicadores). Ano e Mês em blocos, Conta em lista (página 2). Ano e Mês não aceitam limpar.
- **Sem selo "Dados fictícios" na tela**, a pedido do usuário. O README e o case continuam declarando que os dados são sintéticos.

