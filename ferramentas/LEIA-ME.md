# Ferramentas do projeto Gestão Financeira

Scripts que **geram o relatório** (visuais, páginas, tema, indicadores do painel de filtros e medidas em HTML), **verificam os dados** e **conferem os números** contra um cálculo independente. Rodar o gerador de novo reproduz o projeto byte a byte (conferido na fase 5).

Requisitos: Windows, Power BI Desktop, Python 3 com `Pillow`, `jsonschema` e `referencing`. Os scripts de interface (`*.ps1`, `captura_janela.py`, `ui.ps1`) só servem para testar no Desktop.

> Antes de regerar, **feche o Power BI Desktop** e faça uma cópia do projeto. Os scripts reescrevem arquivos do relatório e do modelo.

## Ordem de uso

| Etapa | Script | O que faz | Exemplo |
|---|---|---|---|
| Dados | `../dados/gerar_base.py` | Gera os 8 CSVs sintéticos (semente 2026) | — |
| Dados | `verificar.py`, `perfil.py` | Checa chaves, saldos e totais dos CSVs; perfila as tabelas | `python verificar.py ../dados` |
| Modelo | `gerar_tmdl.py` | Gera `expressions.tmdl` e as tabelas TMDL (Power Query M) | `python gerar_tmdl.py <modelo>\definition <pasta dos CSVs>` |
| Visuais | `tokens.py` | Paleta, degradês e todo o CSS (animações incluídas) | importado pelos geradores |
| Visuais | `gerar_medidas_html.py` | Reescreve as medidas `HTML:` em `Medidas.tmdl` (anéis, gráfico SVG, menu, painel e **pop-ups ao passar o mouse**) | `python gerar_medidas_html.py <Medidas.tmdl>` |
| Relatório | `gerar_relatorio.py` | Gera tema, 4 páginas, visuais, painel de filtros e indicadores (bookmarks) | `python gerar_relatorio.py <Relatório> 1,2,3,4` |
| QA | `validar_pbir.py` | Valida os JSON do relatório contra os esquemas da Microsoft | `python validar_pbir.py <Relatório>` |
| QA | `reconciliar.py` | Calcula o esperado dos CSVs e confere no modelo aberto. Modos que **imprimem** a consulta DAX: `dax`, `visual`, `grafico`, `popup`, `popup_grafico`, `ref`. Modos que **rodam sozinhos** (precisam da porta do modelo): `dax_real`, `visual_real`, `grafico_real`, `popup_real` (563 conferências dos pop-ups) e `varredura` (35 medidas × 25 contextos: textos quebrados e tags desbalanceadas) | `python reconciliar.py ../dados popup_real <porta>` |
| QA | `consultar_modelo.ps1` | Roda uma consulta DAX no modelo aberto no Desktop (biblioteca ADOMD do próprio Desktop) e grava o resultado em JSON. Usado pelos modos `*_real` | `consultar_modelo.ps1 -porta <porta> -consulta q.dax -saida r.json` |
| QA | `referencia.py` | Valores de referência dos cenários do brief | `python referencia.py ../dados` |
| Interface | `pbi_frente.ps1`, `clicar_janela.ps1`, `ctrl_clicar.ps1`, `captura_janela.py`, `folha.py`, `ui.ps1` | Trazem o Desktop à frente (restaurando a janela se estiver maximizada), clicam, tiram captura da janela e montam folha de contato | `. .\ui.ps1; Inicia; Cap nome` |
| Capturas | `capturas.ps1`, `janela_rect.ps1`, `recortar_pagina.py`, `limpar_contorno.py` | Capturam só a área da página (`Foto`), navegam (`Pagina`, `CtrlCliq`), passam o mouse (`Mouse-Para`) e removem o contorno de edição do visual sob o mouse, copiando a captura em repouso fora do visual | `. .\capturas.ps1; Inicia-Capturas <pasta>; Foto "01-visao-geral"` |

## Notas
- O `validar_pbir.py` aponta uma falha esperada em `report.json`: o esquema 3.4.0 não está publicado.
- As consultas de `reconciliar.py` rodam no modelo aberto (por exemplo pelo MCP de modelagem). A saída esperada é "0 falhas".
- Os cliques de `ui.ps1` usam a escala da janela de 1936×1048 com a página ajustada; recalibre se a janela mudar.
- A porta do modelo muda a cada abertura do Desktop: `Get-NetTCPConnection -OwningProcess (Get-Process msmdsrv).Id -State Listen`. Defina `PYTHONIOENCODING=utf-8` ao rodar `reconciliar.py` no Windows. Com `CONTROLE_ERRO=1`, `popup_real` injeta um valor errado de propósito e precisa terminar com falha.
- Antes de entregar, apague `ferramentas/__pycache__` (guarda o caminho do computador).
- O parâmetro `PastaDados` guarda um caminho absoluto. No repositório ele vem com o marcador neutro `C:\GestaoFinanceira\dados\`; para atualizar os dados, aponte-o para a pasta `dados/` (ou copie a pasta para lá). Ao regerar com `gerar_tmdl.py`, passe esse mesmo valor, nunca um caminho pessoal.
- `capturas.ps1` assume a janela do Desktop em 1386×788 com os painéis recolhidos e a página ajustada (origem 119,110 e escala 0,565 na captura); recalibre `X0`, `Y0`, `E`, `PW` e `PH` se a tela mudar. A janela maximizada é limitada à área útil da tela, por isso o script a restaura antes de posicionar.
- Neste computador, o duplo clique em arquivos do Power BI abriu um Desktop antigo (2023) instalado ao lado, que recusou um `.pbix`. Se acontecer, abra pelo executável da versão atual (pasta `WindowsApps`).
- O visual HTML Content tem margem interna de 15 px; os botões transparentes usam a constante `MG` de `gerar_relatorio.py` para alinhar com o desenho.
