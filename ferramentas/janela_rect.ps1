# Imprime L e T (canto superior esquerdo, em pixels da tela) da janela indicada.
param([long]$hwnd)
Add-Type @"
using System; using System.Runtime.InteropServices;
public class JR { [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware(); }
"@
[JR]::SetProcessDPIAware() | Out-Null
$r = New-Object JR+RECT; [JR]::GetWindowRect([IntPtr]$hwnd, [ref]$r) | Out-Null
Write-Output $r.L; Write-Output $r.T
