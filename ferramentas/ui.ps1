# Auxiliares de automação de interface do Power BI Desktop (coordenadas em pixels da captura da janela).
# Uso: . .\ui.ps1  -> Inicia ($h) ; Cap nome ; Clique x y ; Ctrl x y ; Esp segundos
$script:sp = Split-Path -Parent $MyInvocation.MyCommand.Path
$script:h = $null
function Inicia { $script:h = & "$script:sp\pbi_frente.ps1"; Start-Sleep -Milliseconds 800; return $script:h }
function Esp([double]$s) { Start-Sleep -Milliseconds ([int]($s * 1000)) }
function Clique([int]$x, [int]$y) { & "$script:sp\clicar_janela.ps1" -hwnd $script:h -ix $x -iy $y | Out-Null }
function Ctrl([int]$x, [int]$y) { & "$script:sp\ctrl_clicar.ps1" -hwnd $script:h -ix $x -iy $y }
function Cap([string]$nome) { python "$script:sp\captura_janela.py" $script:h "$script:sp\$nome.png" | Out-Null }
# alvos: tela = (70.6 + 0.752*x, 168 + 0.752*y) para x,y do canvas 1920x1080 (FitToPage na janela 1936x1048)
$script:NAV = @(@(165, 329), @(165, 386), @(165, 443), @(165, 500))
$script:BTN1 = @(1371, 217); $script:BTN2 = @(1337, 217)
$script:PRONTO = @(1357, 894); $script:FECHAR = @(1465, 221); $script:FORA = @(746, 632)
$script:ANO = @{ "2025" = @(1295, 368); "2026" = @(1419, 368) }
$script:MESX = @(1264, 1325, 1386, 1447); $script:MESY = @(455, 504, 553)
$script:CONTA1 = @(1310, 636)
$script:ANO = @{ "2025" = @(1295, 368); "2026" = @(1419, 368) }
function Mes([string]$m) {
  $ordem = @("Jan","Fev","Mar","Abr","Mai","Jun","Jul","Ago","Set","Out","Nov","Dez")
  $i = [array]::IndexOf($ordem, $m)   # 4 colunas x 3 linhas, em coluna: Jan-Mar | Abr-Jun | Jul-Set | Out-Dez
  $col = [math]::Floor($i / 3); $lin = $i % 3
  Clique $script:MESX[$col] $script:MESY[$lin]
}
