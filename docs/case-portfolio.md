# Case: Gestão Financeira, um dashboard de finanças pessoais para pessoas comuns

![Navegação pelas quatro páginas](capturas/demonstracao.gif)

> Dados 100% sintéticos, de uma pessoa fictícia (salário líquido de R$ 4.000 por mês). Nenhuma informação real em nenhum arquivo.

## Problema

Quem controla as próprias finanças quer três respostas: **quanto entrou, quanto saiu e quanto sobrou**, e se está dentro do que planejou. Muitos dashboards financeiros respondem com siglas, comparações de período e dezenas de números por tela, o que afasta justamente quem não é da área. O desafio deste projeto foi o inverso: um painel que qualquer pessoa entende em segundos, mas cujos números são conferidos com rigor.

## O que construí

Um relatório de **quatro páginas** em Power BI, com tema escuro, animações e linguagem do dia a dia:

- **Visão geral:** quatro números de destaque (entrou, saiu, sobrou, guardei), gráfico mês a mês, divisão do dinheiro do mês, ranking de gastos e aviso do orçamento.
- **Fluxo de caixa:** mês a mês por conta, fatura e limite livre dos cartões, gasto fixo e variável, o que ainda está previsto até o fim do ano e o extrato.
- **Orçamento:** quanto foi planejado, quanto foi gasto e quais categorias passaram, uma linha por categoria.
- **Metas e patrimônio:** progresso e prazo de cada meta, quanto está guardado e quanto rendeu.

Dois recursos de interface que exigiram trabalho a mais:

1. **Pop-up ao passar o mouse em todos os visuais.** O gráfico mês a mês, por exemplo, mostra o mês e quanto entrou, saiu e sobrou. O visual HTML Content usado no relatório não aceita páginas de tooltip, então os pop-ups foram feitos em CSS, dentro de cada visual, sem script.
2. **Painel de filtros lateral**, aberto por um botão, com Ano, Mês e, na página 2, Conta. Usa indicadores (bookmarks) que guardam só a visibilidade, para não apagar o que a pessoa filtrou.

| Pop-up no gráfico | Pop-up em uma meta | Painel de filtros |
|---|---|---|
| ![](capturas/07-popup-grafico-mes-a-mes.png) | ![](capturas/12-popup-meta.png) | ![](capturas/05-painel-de-filtros.png) |

## Decisões

- **Público leigo por regra.** Indicadores simples ("quanto entrou", "quanto saiu", "% do que entrou que guardei"), sem comparações de período nem siglas, até cerca de seis números de destaque por página, e cor sempre acompanhada de texto ("Dentro", "Estourou", "No prazo").
- **Regras de cálculo escritas antes do DAX.** Transferências entre contas não contam como entrada nem saída; estornos reduzem a saída; compra no cartão conta na data da compra; o "realizado" e o "previsto" se separam por uma data de corte (28/11/2026); divisão por zero devolve vazio, não 0%.
- **Estados sem dados tratados.** Um mês sem lançamentos mostra "–", "Sem gastos ainda" ou "Sem dados deste mês". Isso foi uma varredura própria, porque foi exatamente aí que apareceram defeitos.
- **O que ficou de fora de propósito.** O filtro "realizado ou previsto" (o bloco "Ainda previsto" cobre dezembro) e o drillthrough, que o pop-up e a tabela de extrato substituem.
- **Layout a partir de uma referência.** A primeira versão foi recusada; a segunda partiu de uma referência visual escolhida pelo dono do projeto, e o painel de filtros veio de uma técnica de tutorial indicada por ele.

## Prova

Os números do relatório foram comparados com um cálculo independente, em Python, direto dos CSVs. Tudo registrado em `docs/matriz-qa.md`.

| Verificação | Resultado |
|---|---|
| 17 medidas × 23 meses realizados contra o cálculo independente | diferença zero; um erro injetado de propósito foi detectado |
| Textos exibidos nos cartões, rosca, medidor e cartões de crédito | 58 de 58 |
| Pontos do gráfico mês a mês | 46 de 46 |
| Números dos pop-ups (gráficos, cartões, rosca, linhas de orçamento, cartões e metas) | 563 de 563; um erro injetado também foi detectado |
| Varredura de textos quebrados e tags abertas, 35 medidas HTML × 25 contextos | 0 ocorrências |
| Cenários da matriz de QA | 25 aprovados, 3 pendentes, 3 fora do escopo, 0 reprovados |
| Defeitos achados e corrigidos durante a conferência | 12 |

Exemplos de defeitos achados pela conferência: botões transparentes 15 px fora do desenho (o visual tem margem interna de 15 px), meses sem dados que mostravam "R$ " vazio, contraste de texto abaixo de 4,5:1, e um gasto líquido negativo (estorno maior que a compra) que saía como "R$ -19,90" com barra sem largura.

## Limites

- **Só foi testado no Power BI Desktop, em modo edição.** Não foi publicado nem testado no Power BI Service; não há link ao vivo.
- Teclado, leitor de tela e outras resoluções não foram avaliados; o desempenho não foi medido.
- Os pop-ups dependem do mouse; em tela de toque não aparecem.
- O projeto `.pbip` exige um Power BI Desktop recente (versão de novembro de 2026 ou mais nova) no Windows, e o parâmetro `PastaDados` precisa apontar para a pasta `dados/` (ver README).
- Os dados são fictícios: o dashboard não foi usado com finanças reais.

## Como usei a IA

O modelo, as medidas DAX, o relatório e os scripts foram construídos **com o Claude Code e o servidor MCP de modelagem do Power BI**, em fases (planejar, preparar dados, modelar, construir, validar, entregar). O dono do projeto definiu o objetivo, o público e a persona, aprovou o plano e as regras de cálculo, escolheu a referência de layout e pediu os pop-ups e o painel de filtros. A IA propôs as regras, escreveu e revisou o código, rodou as conferências e operou o Desktop para os testes e as capturas. Os scripts em Python (dados, relatório e conferências) foram escritos com a IA.

O resultado foi conferido por **cálculo independente**, não pela confiança no código gerado: cada número de destaque, cada pop-up e cada ponto de gráfico foi comparado com um valor calculado à parte, com teste de controle para provar que a conferência acusa erro quando há erro. O registro completo de cada fase está em `Log-do-Projeto.md`.

## Arquivos

- Repositório: https://github.com/arthurcostta/gestao-financeira-bi
- Relatório: `Gestão-Financeira.pbip` (projeto em texto, com o relatório e o modelo)
- Vídeo: https://youtu.be/tYsQPBVIoRI (1 min 47 s, gravação de tela do Desktop)
- Dados sintéticos e gerador: `dados/` (`gerar_base.py`, dicionário em `README-base.md`)
- Documentação: `docs/` (indicadores, regras, páginas e interações, matriz de QA)
- Scripts: `ferramentas/` (`LEIA-ME.md` explica a ordem de uso)
