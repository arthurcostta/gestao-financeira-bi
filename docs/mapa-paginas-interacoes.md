# Mapa de páginas e interações: Gestão Financeira

- **Projeto e versão:** Gestão-Financeira, PBIP, relatório v3.2 (29/11/2026: v2 do layout, painel de filtros por indicadores e pop-ups ao passar o mouse). O v1 (cartões simples) foi trocado após o usuário apresentar uma referência visual (painel escuro com menu lateral, anéis de progresso e gráficos com brilho) e pedir animações.
- **Público e tela:** pessoas comuns, sem termos técnicos. Tela 1920×1080, ajuste "caber na página". Português do dia a dia, no máximo cerca de 6 números de destaque por página.
- **Tema:** escuro, índigo com neon (`Gestão-Financeira.Report/StaticResources/RegisteredResources/dark-fintech.json`, gerado por script). Cor sempre acompanhada de texto (selos "Dentro", "Estourou", "No prazo", "Atrasada").
  - Entrou = verde, Saiu = rosa, Sobrou = ciano, Guardei = violeta, alerta = âmbar.
- **Estrutura fixa de toda página:** menu lateral (HTML) com 4 itens e um medidor de progresso das metas; barra superior com título, período e o botão **Filtros** (mostra o ano e o mês escolhidos e, na página 2, a conta). Não há selo "Dados fictícios" na tela; a informação de que os dados são sintéticos fica no README e no case.
- **Abertura:** página 1, mês Nov/2026 ("Dados até 28/11"). Todo filtro de mês começa em Nov/2026.
- **Animações (CSS dentro do visual HTML Content):** cartões sobem e aparecem; anéis e rosca se desenham; porcentagens contam de 0 até o valor; linhas do gráfico são desenhadas e os pontos surgem em cascata; barras crescem com brilho passando; selo "Estourou" pulsa; logotipo flutua. Como o visual é refeito a cada filtro, **a animação recomeça a cada troca de mês ou de página**.

## Páginas

| Página | Pergunta | Visual e motivo da escolha | Medida e grão | Filtros e estado inicial | Interação e sincronização | Detalhe | Critério de aceite |
|---|---|---|---|---|---|---|---|
| 1 Visão geral | Quanto entrou, quanto saiu e quanto sobrou? | 4 cartões com anel: o círculo mostra a fatia do que entrou (Entrou = 100%); número grande ao lado | `HTML: Quanto entrou/saiu/sobrou/Guardei` (mês) | Mês Nov/2026 | Mês filtra os 4 | Texto de apoio em cada cartão | Nov/2026: entrou R$ 6.000,00, saiu R$ 4.242,78, sobrou R$ 1.757,22, guardei R$ 440,00 |
| 1 | O dinheiro foi para onde ao longo do tempo? | Linha com área (entrou × saiu), 23 meses realizados; linha tracejada e pulso no mês escolhido | `HTML: Mês a mês`, medidas `Quanto entrou` e `Quanto saiu` por mês, ignorando o filtro de mês | Só meses realizados | Ano e Mês só movem o destaque. Clique no ranking não filtra (A17b) | Eixo em "R$ x mil" | Último ponto (nov/2026) = R$ 6.000,00 de entrada e R$ 4.242,78 de saída (conferido na captura). Reconciliar os demais pontos com `fato_lancamentos` na fase 5 |
| 1 | Em que o dinheiro do mês foi dividido? | Rosca com 4 fatias e legenda com valor e % | `HTML: Para onde foi o dinheiro` (Essencial, Lazer e desejos, Guardei, Sobrou ou faltou) | Mês | Ranking não filtra | "Faltou" em rosa quando a conta não fechou | Nov/2026: 54% / 16% / 7% / 22% |
| 1 | Onde mais gastei? | Barras horizontais nativas, 11 categorias com rótulo de valor; nativo para manter clique e dica | `Quanto saiu` por `dim_categoria[categoria]`, ordem decrescente | Mês | Clique filtra só o cartão "Saiu" (outros em Sem filtro, A17b) | Dica nativa com categoria, valor e % do que saiu (Moradia 41,1%) | Moradia R$ 1.744, Alimentação R$ 1.268 |
| 1 | Estou dentro do orçamento? | Medidor circular com cor por faixa (verde, âmbar, rosa) e frase de apoio | `HTML: Aviso do orçamento` (% gasto do orçado; categorias estouradas) | Mês | Ranking não filtra | Lista as categorias estouradas | Nov/2026: R$ 4.242,78 de R$ 4.255,90; Lazer, Moradia e Vestuário estouraram |
| 2 Fluxo de caixa | Como foi o dinheiro mês a mês nesta conta? | Mesmo gráfico de linha, versão grande | `HTML: Mês a mês (grande)` | Mês; Conta (várias) | Conta filtra o gráfico, os cartões, o fixo × variável e o extrato | | Com a conta "Cartão de Crédito A", o gráfico e os cartões mudam (pendente: execução na fase 5) |
| 2 | Quanto devo no cartão e quanto ainda posso usar? | Uma linha por cartão: fatura aberta, barra de uso do limite e limite livre | `HTML: Cartões` | Mês | Conta filtra | Cor por faixa de uso do limite (60% e 85%) | Cartão A: R$ 1.184,06 de R$ 2.500,00 |
| 2 | O que se repete e o que varia? | Barra dividida em fixo e variável | `HTML: Fixo e variável` | Mês, Conta | | | Nov/2026: R$ 1.850,90 fixo, R$ 2.391,88 variável |
| 2 | O que ainda está previsto até o fim do ano? | Três linhas (vai entrar, vai sair, vou guardar) | `HTML: Ainda previsto` | Ignora o mês (sempre o futuro) | Mês em "Sem filtro" | Frase "só o que já está programado" | R$ 6.000,00 / R$ 2.087,26 / R$ 440,00 |
| 2 | Qual foi cada lançamento? | Tabela nativa (data, descrição, subcategoria, valor) | `fato_lancamentos` | Realizado; receitas e despesas | Mês e Conta filtram | Cabeçalhos em português | 12+ linhas de Nov/2026 |
| 3 Orçamento | Quanto planejei, quanto gastei, quantas categorias estouraram? | 3 cartões com anel (cor muda com a faixa) | `HTML: Orçado do mês`, `Gasto no orçamento`, `Categorias estouradas` | Mês | Mês filtra | | R$ 4.255,90 / R$ 4.242,78 / 3 |
| 3 | Cada categoria está dentro ou acima? | Linha por categoria com barra, marca do orçado e selo | `HTML: Orçamento por categoria` | Mês | Orçamento ignora filtro de conta (F7) | Valor acima do orçado em rosa | 11 categorias; 3 "Estourou" |
| 4 Metas e patrimônio | Quanto falta e em quantos meses para cada meta? | Uma faixa por meta: barra, valores, "faltam R$ x · chega em mês/ano", selo | `HTML: Metas` (inclui rendimento estimado de 0,5% ao mês, D1) | Posição no mês | | Frase do rendimento no rodapé | Reserva R$ 6.544,41 de R$ 10.000 (65%), atrasada, chega em fev/2028 |
| 4 | Quanto tenho guardado e quanto rendeu? | 2 cartões com anel (rendimento como parte do guardado) | `HTML: Quanto tenho guardado`, `Quanto rendeu` | Posição no mês | | | R$ 13.768,76 e R$ 1.068,76 |
| 4 | Como o guardado cresceu? | Linha com área em violeta, 23 meses, destaque no mês escolhido | `HTML: Evolução do guardado` | Só realizado | Ano e Mês só movem o destaque | | Curva crescente até R$ 13.768,76 |

## Elementos de toda página
| Elemento | O que faz | Observação |
|---|---|---|
| Menu lateral (HTML) + 4 botões transparentes | Navega entre as páginas; item ativo realçado; realce ao passar o mouse | No Desktop, Ctrl+clique segue o botão (testado de Visão geral para Fluxo de caixa) |
| Medidor "Progresso das suas metas" | Mostra guardado nas metas e % do alvo | Responde ao mês |
| Botão **Filtros** + painel lateral | Abre a gaveta de filtros (tela escurecida atrás; clicar fora, no X ou em "Pronto" fecha). A gaveta traz um resumo "Você está vendo", **Ano** (blocos), **Mês** (blocos) e, na página 2, **Conta** (lista). Ano e Mês começam em 2026 e Nov, são de escolha única obrigatória e valem para as 4 páginas; a Conta vale só para a página 2 | Técnica de painel de filtro por indicadores (bookmarks) de [Hashtag Treinamentos](https://www.hashtagtreinamentos.com/painel-de-filtro-no-power-bi): 2 indicadores por página (aberto e fechado) que guardam só a visibilidade, com "Dados" desligado (`suppressData`) para não limpar o que o usuário filtrou. No Desktop, Ctrl+clique abre e fecha |
| (Conta) | Só na página 2, não sincronizada (F11) | Vive no painel de filtros |

## Interações
| Origem e ação | Destino | Campos enviados | Contexto preservado | Ao limpar | Verificação |
|---|---|---|---|---|---|
| Ano e Mês (painel) | KPIs, rosca, medidor, ranking, orçamento, metas, tabela | `ano`, `nome_mes_curto` | Conta, categoria | Escolha única obrigatória: não limpa | Executada: Mar/2025 (versão anterior, lista de meses) e Mar/2026 (painel): mudaram KPIs, rosca, ranking, medidor, extrato e o destaque do gráfico; animação recomeçou |
| Ano e Mês (painel) | Gráfico mês a mês e evolução | só destaque | Todos os meses continuam visíveis (a tabela de meses do gráfico ignora os filtros de ano e mês) | | Executada (idem); defeito achado e corrigido: ao trocar de `mes_ano` para ano + mês, a linha zerava até a tabela de meses sobrescrever também `ano` e `nome_mes_curto` |
| Clique no ranking (nativo) | Cartão "Saiu" | `categoria` | | Clicar de novo limpa | Executada (fase 5, A17b): só o "Saiu" muda (R$ 1.268,48 para Alimentação em Nov/2026); os demais ficam; 2º clique limpa |
| Conta (painel, pág. 2) | Gráfico, cartões, fixo × variável, extrato, botão Filtros | `nome_conta` | Ano e mês | Todas as contas | Executada: Cartão de Crédito A em Mar/2026 mudou o gráfico (só saídas), o cartão (R$ 875,21), o fixo × variável e o extrato; o botão mostrou os dois chips. Executada também a conferência de F11: páginas 1 e 4 não mudam com a conta (fase 5) |
| Menu lateral | Página escolhida | | Ano e mês (sincronizados) | | Executada: Ctrl+clique em Fluxo de caixa |

## Decisões de design deste relatório
- O filtro de **Status** (Realizado/Previsto) foi omitido: o relatório mostra só o realizado e o bloco "Ainda previsto" cobre o futuro. Registrado no PRD.
- O ranking mostra **as 11 categorias** em vez do "Top 5" do rascunho do PRD. Motivo: para leigos, ver todas é mais simples que decidir o corte.
- O fundo do cartão vem do visual (nativo), não do HTML, para não perder cantos arredondados e evitar a faixa de 30 px que o visual HTML Content não preenche.
- Visual de conteúdo em HTML/SVG foi usado quando agregou: anéis, linha com área, rosca, medidor e animação. Visuais nativos ficaram onde há clique ou dica (ranking, extrato, filtros).
- Limitação conhecida: o visual HTML Content só aceita o que o saneador permite. `@keyframes`, `@property`, SVG com `pathLength` e degradês funcionaram; **scripts não** (sem JavaScript no visual).
- **Botões nativos sem texto:** o texto de botões de ação não apareceu no Desktop (nem no menu nem no "Pronto"). Os rótulos são desenhados em HTML e o botão nativo fica transparente por cima, só com a ação e o realce ao passar o mouse.
- **Cor do bloco selecionado:** os blocos de Ano e Mês selecionados saem em cinza escuro (padrão do Power BI); a cor não é configurável no visual de segmentação.
- **Seleção estrita:** Ano e Mês não aceitam limpar. Assim o relatório sempre mostra um mês, que é o que os cenários de aceite cobrem.
- **Margem do visual HTML Content:** o conteúdo desenhado começa a 15 px de cada borda do contêiner. Os botões transparentes (menu, X, Pronto, Filtros) são posicionados com essa margem; sem ela o clique ficava fora do desenho (defeito D-1 do QA).
- **Estados sem dados:** meses sem dados realizados (Dez/2026) mostram "–", "Sem gastos ainda" e "Sem dados deste mês". "Ainda não começou" vale só para meta antes da data de início (Curso de especialização, antes de abr/2025).

## Pop-ups ao passar o mouse (pedido do usuário em 29/11/2026)
Em vez de uma página de tooltip (que o visual HTML Content não aceita, pois não identifica o ponto sob o mouse), cada visual traz o próprio pop-up, feito em CSS puro (`:hover`, sem script). Os números do pop-up usam as mesmas medidas do visual, então não há segunda fonte para divergir.

| Visual | Gatilho | O que aparece | Forma |
|---|---|---|---|
| Mês a mês (p1 e p2) | Mouse sobre um mês (faixa invisível por mês) | Mês por extenso, **Entrou**, **Saiu** e **Sobrou** (em rosa quando negativo); guia vertical e pontos realçados | Caixa dentro do gráfico, à direita do mês (à esquerda depois da metade) |
| Evolução do guardado (p4) | Mouse sobre um mês | Mês, **Total guardado**, **Guardei no mês**, **Rendeu no mês** | Idem |
| Quanto entrou / saiu / sobrou / guardei (p1) | Mouse no cartão | De onde veio (entradas), onde mais gastou (4 maiores), como chegamos ao sobrou (entrou − saiu), onde guardou (poupança e investimentos) | Painel que cobre o visual |
| Orçado, gasto e categorias estouradas (p3) | Mouse no cartão | Maiores orçamentos, quem mais gastou do planejado, quem passou do planejado (+R$ acima) | Idem |
| Guardado e rendeu (p4) | Mouse no cartão | Poupança × investimentos; rendeu no período, desde o início e dinheiro investido | Idem |
| Para onde foi o dinheiro (p1) | Mouse em uma **fatia** ou na **linha da legenda** | Essencial e Lazer: 5 maiores itens; Guardei: poupança e investimentos; Sobrou/Faltou: entrou − saiu − guardei | Painel que cobre o visual |
| Seu orçamento do mês (p1) | Mouse no medidor | 5 categorias mais perto do limite, com % e valores | Idem |
| Fixo e variável, Ainda previsto (p2) | Mouse na barra ou na linha | Maiores itens fixos e variáveis; o que ainda vai entrar, sair e ser guardado | Idem |
| Cartões de crédito (p2) | Mouse em uma linha | Uso do limite e as 3 maiores compras do mês no cartão | Balão sob a linha (acima na última) |
| Orçamento por categoria (p3) | Mouse em uma linha | As 4 maiores subcategorias da categoria no mês | Balão sob a linha (acima nas 4 últimas) |
| Metas (p4) | Mouse em uma meta | Começou em, já tinha guardado, aporte planejado por mês, prazo combinado | Balão sob a linha (acima nas 2 últimas) |
| Progresso das suas metas (menu) | Mouse no cartão | Percentual de cada meta | Painel que cobre o visual |
| Onde mais gastei (p1, nativo) | Mouse na barra | Categoria, valor e % do que saiu | Dica nativa do Power BI |

- **Fora dos pop-ups:** menu, títulos, botão Filtros e painel de filtros (não têm dado) e a tabela "Extrato do mês" (já é o detalhe).
- **Regras técnicas descobertas** (ver `Esteira-Licoes.md`): o `.card` só tem a altura do conteúdo, então o painel é **irmão** do `.card` com `position:fixed` e abre por `:root:has(.hk:hover)`; elementos sobrepostos precisam de `pointer-events:none` (o centro da rosca cobria as fatias); a animação de entrada do `.card` cria um bloco de referência próprio e quebra `fixed` se o painel estiver dentro dele.
- **Limite:** o pop-up só abre onde há mouse. Em tela de toque ou no celular não há pop-up.
