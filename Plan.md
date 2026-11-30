# Plan: Dashboard Gestão Financeira

Plano por fases, seguindo a esteira `powerbi-esteira` v0.1. Cada fase entrega algo verificável.

| Fase | O que entrega | Arquivos tocados | Complexidade | Modelo | Riscos e consultas ao usuário |
|---|---|---|---|---|---|
| 0 Setup | `Claude.md`, `PRD.md`, `Plan.md`, `Log-do-Projeto.md`; skills registradas | raiz do projeto | Baixa | Haiku | Registro das skills em `~/.claude/skills` aguardando permissão. Usuário aprova o PRD |
| 1 Planejar | `docs/brief-indicadores.md` com indicadores simples e exemplos de aceite | `docs/` | Média | Sonnet | Nomes dos indicadores em linguagem simples |
| 2 Preparar dados | Power Query M das 8 tabelas (parâmetro `PastaDados`, cultura `en-US`), `docs/mapa-fontes-regras.md` | `SemanticModel`, `docs/` | Média | Sonnet | Caminho relativo dos CSVs no repositório |
| 3 Modelar | Relacionamentos, calendário, tabela de medidas, DAX | `SemanticModel` | Alta | Sonnet, revisão Opus | Contexto de filtro de transferências, estornos e previsto |
| 4 Construir relatório | Tema, componentes HTML/SVG, 4 páginas, `docs/mapa-paginas-interacoes.md` | `Report`, `tema/` | Alta | Sonnet | HTML Content registrado no projeto? Fontes externas bloqueadas? |
| 5 Validar | `docs/matriz-qa.md`, testes de interação executados pela IA | `docs/`, cópia de backup | Média | Opus desenha, Sonnet executa | Automação de tela frágil; cenário vira pendente se não automatizar |
| 6 Entregar | Capturas, GIF, README, `docs/case-portfolio.md` | `docs/`, `entrega/` | Média | Sonnet | Publicação no GitHub é decisão do usuário. **Antes do push**: trocar `PastaDados` por valor neutro e buscar o nome do usuário do Windows nos arquivos do projeto (L-006). Sem `.pbix` desde 30/11/2026 (decisão do usuário) |
| 7 Retrospectiva | Retrospectiva, lições, esteira v1.0 | `Log-e-Memoria/`, skills | Baixa | Sonnet | Aplicar só mudanças confirmadas |

Referência: [[Regra-80-15-5-Guia-Rapido]] e [[Project-Plan-Mode-Prompt]].

Plano detalhado aprovado na sessão de 28/11/2026 (arquivo de plano local da ferramenta, fora do projeto).
