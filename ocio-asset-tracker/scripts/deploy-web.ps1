param(
  [Parameter(Mandatory)] [string] $SqlServer,
  [Parameter(Mandatory)] [string] $SqlUser,
  [Parameter(Mandatory)] [string] $SqlPasswordB64,   # base64, so no character can upset the command line
  [Parameter(Mandatory)] [ValidateSet('legacy', 'hardened')] [string] $Posture,
  [Parameter(Mandatory)] [string] $BuildRef
)
# Runs on the web VM through Azure Run Command (infra/terraform/deploy.tf).
# Writes app/ (embedded below by Terraform: text gzip+base64, images base64)
# to C:\inetpub\assettracker, fills in Web.config, points the IIS Default Web
# Site at it and checks /health.aspx. ASP.NET compiles the pages itself on
# first request, so no build tools are needed. Windows PowerShell 5.1.
$ErrorActionPreference = 'Stop'
$SqlPassword = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($SqlPasswordB64))
# __PAYLOAD__

function Expand-Payload([string] $b64) {
  $ms = New-Object IO.MemoryStream(, [Convert]::FromBase64String($b64))
  $gz = New-Object IO.Compression.GZipStream($ms, [IO.Compression.CompressionMode]::Decompress)
  $out = New-Object IO.MemoryStream
  try { $gz.CopyTo($out); , $out.ToArray() } finally { $gz.Dispose() }
}

$root = 'C:\inetpub\assettracker'
$stage = "$root.new"
if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
New-Item -ItemType Directory -Path $stage | Out-Null

$data = $Payload | ConvertFrom-Json
$n = 0
foreach ($kind in 'text', 'binary') {
  foreach ($p in $data.$kind.PSObject.Properties) {
    $dest = Join-Path $stage ($p.Name -replace '/', '\')
    New-Item -ItemType Directory -Path (Split-Path $dest) -Force | Out-Null
    [byte[]] $bytes = if ($kind -eq 'text') { Expand-Payload $p.Value } else { , [Convert]::FromBase64String($p.Value) }
    [IO.File]::WriteAllBytes($dest, $bytes)
    $n++
  }
}

$legacy = $Posture -eq 'legacy'
$tokens = @{
  '__CONNECTION_STRING__' = [Security.SecurityElement]::Escape("Server=$SqlServer,1433;Database=AssetTracker;User ID=$SqlUser;Password=$SqlPassword;Connect Timeout=15")
  '__POSTURE__'           = $Posture
  '__BUILD_REF__'         = $BuildRef
  '__DEBUG__'             = $(if ($legacy) { 'true' } else { 'false' })
  '__CUSTOM_ERRORS__'     = $(if ($legacy) { 'Off' } else { 'RemoteOnly' })
  '__TRACE__'             = $(if ($legacy) { 'true' } else { 'false' })
  '__HTTP_ERRORS__'       = $(if ($legacy) { 'Detailed' } else { 'DetailedLocalOnly' })
}
$cfgPath = Join-Path $stage 'Web.config'
$cfg = [IO.File]::ReadAllText($cfgPath)
foreach ($k in $tokens.Keys) { $cfg = $cfg.Replace($k, $tokens[$k]) }
[IO.File]::WriteAllText($cfgPath, $cfg, (New-Object Text.UTF8Encoding($false)))

# Swap the new build in.
Import-Module WebAdministration
Stop-WebAppPool -Name DefaultAppPool -ErrorAction SilentlyContinue
Start-Sleep 2
if (Test-Path $root) { Remove-Item $root -Recurse -Force }
Rename-Item $stage $root
& icacls $root /grant 'IIS_IUSRS:(OI)(CI)RX' /T /Q | Out-Null
Set-ItemProperty 'IIS:\AppPools\DefaultAppPool' -Name managedRuntimeVersion -Value 'v4.0'
Set-ItemProperty 'IIS:\Sites\Default Web Site' -Name physicalPath -Value $root
Start-WebAppPool -Name DefaultAppPool
Write-Output "deployed $n files (build $BuildRef, posture $Posture) to $root"

# First request compiles the site; give it time.
for ($i = 1; $i -le 20; $i++) {
  try {
    $r = Invoke-WebRequest -Uri 'http://localhost/health.aspx' -UseBasicParsing -TimeoutSec 120
    Write-Output "health: $($r.StatusCode) $($r.Content)"
    exit 0
  } catch {
    $msg = $_.Exception.Message
    if ($_.Exception.Response) {
      $sr = New-Object IO.StreamReader($_.Exception.Response.GetResponseStream())
      $body = $sr.ReadToEnd() -replace '<[^>]+>', ' ' -replace '\s+', ' '
      $msg += ' ' + $body.Substring(0, [Math]::Min(300, $body.Length))
    }
    Write-Output "health check $i/20 failed: $msg"
    Start-Sleep 15
  }
}
throw 'Asset Tracker did not become healthy'
