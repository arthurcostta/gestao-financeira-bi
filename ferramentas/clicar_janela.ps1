param([long]$hwnd, [int]$ix, [int]$iy)
# Converte coordenadas da imagem (PrintWindow) em coordenadas de tela e clica.
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class M2 {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
}
"@
[M2]::SetProcessDPIAware() | Out-Null
$r = New-Object M2+RECT
[M2]::GetWindowRect([IntPtr]$hwnd, [ref]$r) | Out-Null
$x = $r.L + $ix; $y = $r.T + $iy
[M2]::SetCursorPos($x, $y) | Out-Null
Start-Sleep -Milliseconds 250
[M2]::mouse_event(0x0002, 0, 0, 0, [UIntPtr]::Zero)
[M2]::mouse_event(0x0004, 0, 0, 0, [UIntPtr]::Zero)
Start-Sleep -Milliseconds 300
Write-Output "clicou em tela ($x,$y); janela L=$($r.L) T=$($r.T)"
