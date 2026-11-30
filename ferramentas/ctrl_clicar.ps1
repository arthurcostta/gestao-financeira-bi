param([long]$hwnd, [int]$ix, [int]$iy)
# Ctrl + clique em coordenadas da imagem da janela (segue botões de ação no modo edição do Desktop).
Add-Type @"
using System; using System.Runtime.InteropServices;
public class K10 { [DllImport("user32.dll")] public static extern void keybd_event(byte b, byte s, uint f, UIntPtr e); }
"@
$sp = Split-Path -Parent $MyInvocation.MyCommand.Path
[K10]::keybd_event(0x11, 0, 0, [UIntPtr]::Zero)
Start-Sleep -Milliseconds 200
& "$sp\clicar_janela.ps1" -hwnd $hwnd -ix $ix -iy $iy | Out-Null
[K10]::keybd_event(0x11, 0, 2, [UIntPtr]::Zero)
