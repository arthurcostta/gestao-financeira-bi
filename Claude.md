# Claude.md: Dashboard Gestão Financeira (Power BI)

Regras e papéis da IA neste projeto. Segue a esteira `powerbi-esteira` (versão v0.1).

## Contexto
- Objetivo: dashboard de finanças pessoais para portfólio, feito para pessoas comuns.
- Dados: **100% sintéticos**, gerados por `dados/gerar_base.py` (seed 2026). Período jan/2025 a dez/2026, data de corte 2026-11-28. Dicionário em `dados/README-base.md`.
- Ambiente: PBIP nesta pasta, Power BI Desktop, MCP de modelagem, visual HTML Content 2.0.0.0 (`visuais/`).

## Papéis da IA
- Planeja, prepara dados, modela, constrói e valida com as skills `powerbi-*`.
- Executa os testes de interação e as capturas e monta o GIF da entrega; o vídeo é uma gravação de tela feita pelo usuário (decisão de 30/11/2026).
- Mantém o `Log-do-Projeto.md` e propõe lições para a esteira.
- Sugere o modelo (Sonnet, Haiku, Opus) antes de cada fase.

## Regras
- Público leigo: linguagem do dia a dia, sem MoM, YoY, YTD nem siglas, no máximo cerca de 6 números de destaque por página.
- Nenhum nome, e-mail, empresa ou instituição real em arquivo, coluna, descrição ou metadado.
- Nenhuma afirmação sem evidência. Pendente não é aprovado.
- Backup do PBIP antes de editar o relatório. Confirmação antes de criar arquivo fora da lista aprovada.
- Mudanças em skills ou na esteira só depois de proposta e confirmação.

## Arquivos
```
Gestão-Financeira/
├── Claude.md  PRD.md  Plan.md  Log-do-Projeto.md
├── docs/            brief, mapa de fontes, mapa de páginas, matriz de QA, case
├── dados/           CSVs sintéticos + gerar_base.py + README-base.md
├── visuais/         HTML-Content.2.0.0.pbiviz
├── Gestão-Financeira.pbip  .SemanticModel  .Report
```
