# Executa uma consulta DAX no modelo aberto no Power BI Desktop e grava o resultado em JSON (lista de linhas).
# Uso: dax.ps1 -porta 50409 -consulta arq.dax -saida arq.json
param([int]$porta, [string]$consulta, [string]$saida)
$bin = Split-Path (Get-Process PBIDesktop | Select-Object -First 1 -ExpandProperty Path)
Add-Type -Path (Join-Path $bin "Microsoft.PowerBI.AdomdClient.dll")
$cn = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$porta")
$cn.Open()
$cmd = $cn.CreateCommand()
$cmd.CommandText = [System.IO.File]::ReadAllText($consulta, [System.Text.Encoding]::UTF8)
$rd = $cmd.ExecuteReader()
$linhas = New-Object System.Collections.ArrayList
while ($rd.Read()) {
  $o = [ordered]@{}
  for ($i = 0; $i -lt $rd.FieldCount; $i++) { $o[$rd.GetName($i)] = $rd.GetValue($i) }
  [void]$linhas.Add($o)
}
$rd.Close(); $cn.Close()
$json = ConvertTo-Json -InputObject @($linhas) -Depth 4 -Compress
[System.IO.File]::WriteAllText($saida, $json, (New-Object System.Text.UTF8Encoding($false)))
"linhas: " + $linhas.Count
