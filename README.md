# Gestão Financeira: dashboard de finanças pessoais em Power BI

![Navegação pelas quatro páginas, com pop-ups, painel de filtros e um mês filtrado](docs/capturas/demonstracao.gif)

**Vídeo de demonstração (1 min 47 s):** [assistir no YouTube](https://youtu.be/tYsQPBVIoRI). Gravação de tela do Power BI Desktop, em modo edição, passando pelas quatro páginas, pelos pop-ups e pelo painel de filtros.

Dashboard de finanças pessoais para **pessoas comuns**: diz quanto entrou, quanto saiu, quanto sobrou e se o orçamento está sendo respeitado, em português do dia a dia, sem siglas nem comparações técnicas. É um projeto de portfólio.

> **Os dados são 100% sintéticos.** Foram gerados por `dados/gerar_base.py` (semente 2026) para uma pessoa fictícia com salário líquido de R$ 4.000 por mês. Não há pessoa, empresa, conta ou banco reais em nenhum arquivo. A tela do dashboard não traz um selo sobre isso; esta declaração e o case são o lugar dela.

## O que tem

| Página | Pergunta que responde |
|---|---|
| **Visão geral** | Quanto entrou, saiu, sobrou e guardei? Para onde foi o dinheiro? Onde mais gastei? Estou dentro do orçamento? |
| **Fluxo de caixa** | Como foi mês a mês? Quanto devo nos cartões? O que é fixo e o que varia? O que ainda está previsto até o fim do ano? Qual foi cada lançamento? |
| **Orçamento** | Quanto planejei, quanto gastei e quais categorias passaram do planejado? |
| **Metas e patrimônio** | Quanto falta e em quantos meses para cada meta? Quanto tenho guardado e quanto rendeu? |

![Visão geral](docs/capturas/01-visao-geral.png)

- **Pop-up ao passar o mouse em todos os visuais.** Cada mês dos gráficos mostra quanto entrou, saiu e sobrou; cada cartão, fatia, linha de cartão de crédito, de orçamento e de meta abre o detalhe do que compõe o número. Feito em CSS dentro do próprio visual, sem script.
- **Painel de filtros lateral**, aberto por um botão, com Ano, Mês (e Conta na página 2). Ano e Mês valem para as quatro páginas.
- **Animações** nos anéis, linhas, barras e números, que recomeçam a cada filtro.
- **Estados sem dados tratados:** um mês sem lançamentos mostra "–" e "Sem gastos ainda", nunca um número falso.

| Pop-up no gráfico | Pop-up na rosca | Painel de filtros |
|---|---|---|
| ![Pop-up do gráfico](docs/capturas/07-popup-grafico-mes-a-mes.png) | ![Pop-up da rosca](docs/capturas/09-popup-rosca-essencial.png) | ![Painel de filtros](docs/capturas/05-painel-de-filtros.png) |

Mais capturas em [`docs/capturas/`](docs/capturas/). O texto de apresentação do projeto está em [`docs/case-portfolio.md`](docs/case-portfolio.md).

## Como foi conferido

Os números do dashboard foram comparados com um cálculo independente feito em Python direto dos CSVs. Resultado completo e todas as limitações em [`docs/matriz-qa.md`](docs/matriz-qa.md).

- 17 medidas × 23 meses realizados: diferença zero; um erro injetado de propósito foi detectado.
- 563 conferências dos pop-ups, 58 textos exibidos e 46 pontos do gráfico mês a mês: nenhuma divergência.
- Varredura de textos quebrados e tags desbalanceadas em 35 medidas HTML × 25 contextos: nenhuma ocorrência.
- 31 cenários na matriz: **25 aprovados, 3 pendentes, 3 fora do escopo, 0 reprovados**. 12 defeitos foram achados e corrigidos durante a conferência.

## Como abrir

Abra `Gestão-Financeira.pbip` no **Power BI Desktop para Windows, versão de novembro de 2026 ou mais nova** (foi montado e testado na 2.160). Não há arquivo `.pbix`: o repositório leva o projeto em texto. Antes de ver os números, são dois passos:

1. **Apontar os dados.** Em *Transformar dados > Gerenciar parâmetros*, troque `PastaDados` pelo caminho completo da pasta `dados/` deste repositório, terminando em barra invertida (por exemplo, `C:\Users\voce\gestao-financeira\dados\`), e clique em *Fechar e aplicar*. O valor que vem no repositório é um marcador neutro, `C:\GestaoFinanceira\dados\`; sem a troca, a atualização falha com "Não foi possível localizar uma parte do caminho". Em vez de trocar o parâmetro, também dá para copiar a pasta `dados/` para `C:\GestaoFinanceira\dados\`.
2. **Visual HTML Content.** O relatório usa esse visual (versão 2.0.0). Se o Desktop avisar que ele falta, importe `visuais/HTML-Content.2.0.0.pbiviz` pela opção *Importar um visual de um arquivo*. Em outra máquina, esse passo não foi testado.

No Desktop, os botões do menu e de Filtros seguem com **Ctrl+clique**.

## Estrutura

```
Gestão-Financeira.pbip       projeto do Power BI (relatório e modelo em texto)
dados/                       8 CSVs sintéticos, gerar_base.py e README-base.md (dicionário)
docs/                        brief dos indicadores, mapa de fontes e regras, mapa de páginas e interações,
                             matriz de QA, case e capturas (o vídeo está no YouTube)
ferramentas/                 scripts que geram o relatório e as medidas, conferem os números e automatizam o Desktop
visuais/                     visual HTML Content (ver créditos)
PRD.md, Plan.md, Log-do-Projeto.md, Claude.md    escopo, plano, registro de cada fase e regras do projeto
```

`ferramentas/LEIA-ME.md` explica a ordem de uso. Rodar `gerar_medidas_html.py` e `gerar_relatorio.py` reproduz o relatório e as medidas HTML a partir do código.

## Como foi feito, e com quê

O modelo, as medidas DAX, o relatório e os scripts foram construídos **com apoio do Claude Code e do servidor MCP de modelagem do Power BI**, seguindo um processo em fases (planejar, preparar dados, modelar, construir, validar, entregar), com decisões e revisão humanas em cada porta de saída. Os scripts em **Python** (geração dos dados, do relatório e das conferências) foram escritos com a IA. O registro de cada fase está em [`Log-do-Projeto.md`](Log-do-Projeto.md).

## O que não foi verificado

- **Só foi testado no Power BI Desktop, em modo edição.** Não foi testado no Power BI Service nem publicado; não há link ao vivo.
- Não foram avaliados teclado, leitor de tela e outras resoluções; o desempenho não foi medido.
- Os pop-ups dependem do mouse; em tela de toque não aparecem.
- Abrir o projeto em outra máquina (troca do `PastaDados` e visual HTML Content) não foi testado; só uma cópia limpa nesta máquina.
- O drillthrough previsto no começo foi retirado do escopo: o detalhe está na tabela "Extrato do mês" e nos pop-ups.

## Créditos e licenças

- Visual **HTML Content**, de Daniel Marsh-Patrick, licença MIT: <https://github.com/dm-p/powerbi-visuals-html-content> e <https://html-content.com>. A cópia usada (`HTML-Content.2.0.0.pbiviz`) está em `visuais/`.
- Tema, medidas, scripts e dados deste repositório: autoria do projeto; os dados são fictícios.
