# Capturas da página do relatório no Power BI Desktop (modo edição), já recortadas na área da página.
# Pré-requisito: Desktop aberto com o relatório, painéis laterais recolhidos e a página ajustada à janela.
# Uso:  . .\capturas.ps1 ; Inicia-Capturas ; Pagina 1 ; Foto "01-visao-geral"
# Coordenadas: o canvas 1920x1080 vira (X0 + E*x, Y0 + E*y) na janela; calibre X0, Y0 e E com uma captura da sua tela.
$script:ferr = Split-Path -Parent $MyInvocation.MyCommand.Path
. "$script:ferr\ui.ps1"
$script:X0 = 119; $script:Y0 = 110; $script:E = 0.565       # origem e escala da página na captura da janela
$script:PW = 1085; $script:PH = 610                           # tamanho da página na captura
$script:SAIDA = $null

function Inicia-Capturas([string]$saida) { $script:SAIDA = $saida; New-Item -ItemType Directory -Force $saida | Out-Null; $null = Inicia; Esp 2 }
function Tela([double]$x, [double]$y) { return @([int]($script:X0 + $script:E * $x), [int]($script:Y0 + $script:E * $y)) }
function Cliq([double]$x, [double]$y) { $p = Tela $x $y; Clique $p[0] $p[1] }              # clique simples (painéis e blocos)
function CtrlCliq([double]$x, [double]$y) { $p = Tela $x $y; Ctrl $p[0] $p[1] }              # Ctrl+clique (botões de ação no modo edição)
function Pagina([int]$n) { CtrlCliq 125 (214 + 76 * ($n - 1)); Esp 6 }
function Mouse-Para([double]$x, [double]$y) {
  Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public class MM { [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y); }' -ErrorAction SilentlyContinue
  $r = & "$script:ferr\janela_rect.ps1" -hwnd $script:h
  $p = Tela $x $y; [MM]::SetCursorPos($r[0] + $p[0] - 30, $r[1] + $p[1] - 15) | Out-Null; Start-Sleep -Milliseconds 250
  [MM]::SetCursorPos($r[0] + $p[0], $r[1] + $p[1]) | Out-Null; Start-Sleep -Milliseconds 250
  [MM]::SetCursorPos($r[0] + $p[0] + 1, $r[1] + $p[1] + 1) | Out-Null
}
function Longe { Mouse-Para -50 400 }                                                          # mouse fora da página (sem hover)
function Foto([string]$nome, [double]$espera = 1.0) {
  Start-Sleep -Milliseconds ([int]($espera * 1000))
  $tmp = Join-Path $script:SAIDA "_janela.png"
  python "$script:ferr\captura_janela.py" $script:h $tmp | Out-Null
  python "$script:ferr\recortar_pagina.py" $tmp (Join-Path $script:SAIDA "$nome.png") $script:X0 $script:Y0 $script:PW $script:PH | Out-Null
  Remove-Item $tmp -ErrorAction SilentlyContinue
  "ok $nome"
}
