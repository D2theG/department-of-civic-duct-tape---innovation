param(
  [Parameter(Mandatory)] [string] $SqlUser,
  [Parameter(Mandatory)] [string] $SqlPasswordB64,   # base64, so no character can upset the command line
  [Parameter(Mandatory)] [string] $WebSubnet
)
# Runs on the SQL VM through Azure Run Command (infra/terraform/deploy.tf).
# Recreates the AssetTracker database from db/seed/*.sql, which Terraform
# embeds below as gzip+base64. Windows PowerShell 5.1, no extra modules.
$ErrorActionPreference = 'Stop'
$SqlPassword = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($SqlPasswordB64))
# __PAYLOAD__

function Expand-Payload([string] $b64) {
  $ms = New-Object IO.MemoryStream(, [Convert]::FromBase64String($b64))
  $gz = New-Object IO.Compression.GZipStream($ms, [IO.Compression.CompressionMode]::Decompress)
  $sr = New-Object IO.StreamReader($gz, [Text.Encoding]::UTF8)
  try { $sr.ReadToEnd() } finally { $sr.Dispose() }
}

# SQL from the web subnet only (the NSG says the same; belt and braces).
if (-not (Get-NetFirewallRule -Name 'AssetTracker-SQL' -ErrorAction SilentlyContinue)) {
  New-NetFirewallRule -Name 'AssetTracker-SQL' -DisplayName 'Asset Tracker SQL from web subnet' -Direction Inbound `
    -Protocol TCP -LocalPort 1433 -RemoteAddress $WebSubnet -Action Allow | Out-Null
}

$cs = "Server=localhost;Database=master;User ID=$SqlUser;Password=$SqlPassword;Connect Timeout=30"
$conn = New-Object Data.SqlClient.SqlConnection($cs)
for ($i = 1; $i -le 20; $i++) {
  try { $conn.Open(); break } catch {
    if ($i -eq 20) { throw }
    Write-Output "SQL Server not ready yet ($($_.Exception.Message)); retry $i/20 in 15s"
    Start-Sleep 15
  }
}
try {
  $data = $Payload | ConvertFrom-Json
  foreach ($name in ($data.text.PSObject.Properties.Name | Sort-Object)) {
    $sql = Expand-Payload $data.text.$name
    $batches = [regex]::Split($sql, '^\s*GO\s*$', 'Multiline') | Where-Object { $_.Trim() }
    foreach ($b in $batches) {
      $cmd = $conn.CreateCommand(); $cmd.CommandTimeout = 600; $cmd.CommandText = $b
      [void] $cmd.ExecuteNonQuery()
    }
    Write-Output "applied $name ($($batches.Count) batches)"
  }
  $cmd = $conn.CreateCommand()
  $cmd.CommandText = 'SELECT (SELECT COUNT(*) FROM AssetTracker.dbo.Assets), (SELECT COUNT(*) FROM AssetTracker.dbo.Assignments), (SELECT COUNT(*) FROM AssetTracker.dbo.SoftwareLicenses)'
  $r = $cmd.ExecuteReader(); [void] $r.Read()
  Write-Output ("AssetTracker seeded: {0} assets, {1} assignments, {2} licenses" -f $r[0], $r[1], $r[2])
  $r.Close()
} finally { $conn.Close() }
