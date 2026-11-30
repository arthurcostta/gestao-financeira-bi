param([int]$topmost = 1)
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class W8 {
  [DllImport("user32.dll")] public static extern bool ShowWindowAsync(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
  [DllImport("user32.dll")] public static extern bool IsZoomed(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint f);
}
"@
$p = Get-Process PBIDesktop | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
$h = $p.MainWindowHandle
[W8]::SetProcessDPIAware() | Out-Null
if ([W8]::IsIconic($h) -or [W8]::IsZoomed($h)) { [W8]::ShowWindowAsync($h, 9) | Out-Null; Start-Sleep -Seconds 2 }   # restaura se minimizada ou maximizada (o Windows limita a janela maximizada à área útil da tela)
$after = if ($topmost) { [IntPtr](-1) } else { [IntPtr](-2) }   # HWND_TOPMOST / HWND_NOTOPMOST
[W8]::SetWindowPos($h, $after, 0, 0, 1920, 1040, 0x40) | Out-Null    # SWP_SHOWWINDOW
Write-Output $h
