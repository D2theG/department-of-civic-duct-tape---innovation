<#
.SYNOPSIS
  Map the M365 developer sandbox users onto the DCDTI org chart
  (DCDTI-STD-001 §1 and §3), driven by dcdti-user-mapping.csv.

.DESCRIPTION
  For each row, sets on the Entra ID user:
    jobTitle                   <- JobTitle
    department                 <- Department   (org: bgi | bpi | ocio, or dcdti for the Secretary)
    employeeOrgData.division   <- Division     (sub_org: cpe, rpo, oao, sle, fdo, cso, plt; empty for org heads)
    companyName                <- CompanyName  (agency: dcdti)
    employeeType               <- EmployeeType (identity class: simulated-persona | real-lab-operator)
    manager                    <- ManagerUPN   (removed when empty)
  Names, UPNs and e-mail addresses are not touched.

  Needs Microsoft Graph PowerShell and a User Administrator (or Global
  Administrator) sign-in:
    Install-Module Microsoft.Graph.Authentication -Scope CurrentUser
    Connect-MgGraph -Scopes User.ReadWrite.All

.EXAMPLE
  ./Set-DcdtiUserMapping.ps1 -WhatIf     # show what would change
  ./Set-DcdtiUserMapping.ps1             # apply
#>
[CmdletBinding(SupportsShouldProcess)]
param(
  [string] $CsvPath = (Join-Path $PSScriptRoot 'dcdti-user-mapping.csv')
)
$ErrorActionPreference = 'Stop'

if (-not (Get-MgContext)) { throw 'Not signed in: run Connect-MgGraph -Scopes User.ReadWrite.All first.' }

$rows = Import-Csv -Path $CsvPath
$base = 'https://graph.microsoft.com/v1.0'

# Resolve every UPN (and manager UPN) to an object ID up front, so a typo
# stops the run before anything changes.
$ids = @{}
foreach ($upn in ($rows.UserPrincipalName + ($rows.ManagerUPN | Where-Object { $_ })) | Sort-Object -Unique) {
  try {
    $ids[$upn] = (Invoke-MgGraphRequest -Method GET -Uri "$base/users/$([uri]::EscapeDataString($upn))?`$select=id").id
  } catch {
    throw "User '$upn' not found in this tenant: $($_.Exception.Message)"
  }
}

foreach ($r in $rows) {
  $id = $ids[$r.UserPrincipalName]
  $body = @{
    jobTitle        = $r.JobTitle
    department      = $r.Department
    companyName     = $r.CompanyName
    employeeType    = $r.EmployeeType
    employeeOrgData = @{ division = $(if ($r.Division) { $r.Division } else { $null }) }
  }
  $div = if ($r.Division) { $r.Division } else { '-' }
  $summary = "{0} -> {1} / {2} / {3}" -f $r.DisplayName, $r.Department, $div, $r.JobTitle
  if ($PSCmdlet.ShouldProcess($r.UserPrincipalName, "set $summary")) {
    Invoke-MgGraphRequest -Method PATCH -Uri "$base/users/$id" -Body ($body | ConvertTo-Json -Depth 3) -ContentType 'application/json' | Out-Null
    Write-Host "updated  $summary"
  }

  if ($r.ManagerUPN) {
    if ($PSCmdlet.ShouldProcess($r.UserPrincipalName, "set manager $($r.ManagerUPN)")) {
      $ref = @{ '@odata.id' = "$base/users/$($ids[$r.ManagerUPN])" } | ConvertTo-Json
      Invoke-MgGraphRequest -Method PUT -Uri "$base/users/$id/manager/`$ref" -Body $ref -ContentType 'application/json' | Out-Null
      Write-Host "manager  $($r.DisplayName) -> $($r.ManagerUPN)"
    }
  } elseif ($PSCmdlet.ShouldProcess($r.UserPrincipalName, 'remove manager (top of the org chart)')) {
    try {
      Invoke-MgGraphRequest -Method DELETE -Uri "$base/users/$id/manager/`$ref" | Out-Null
      Write-Host "manager  $($r.DisplayName) -> (none)"
    } catch {
      # 404: no manager was set, which is what we want.
      if ("$($_.Exception.Message) $($_.ErrorDetails)" -notmatch '404|NotFound|Request_ResourceNotFound') { throw }
    }
  }
}
