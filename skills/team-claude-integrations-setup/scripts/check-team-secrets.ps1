<#
  check-team-secrets.ps1 -- team-claude-integrations-setup
  Author:  Jibril Sulaiman (with Claude Code)
  Date:    2026-11-21
  Lives:   skills/team-claude-integrations-setup/scripts/check-team-secrets.ps1
  What:    Lists which team keys are set on this computer and where (file, environment
           variable, both or missing). It checks only that each one exists and is not
           empty. It never reads out, prints or measures a value.
  Why:     So Claude can see what is already set up without ever loading a key. Safe for
           Claude to run.

      & "<skill folder>\scripts\check-team-secrets.ps1"
#>

# ---- config ----------------------------------------------------------------------------
$KeyFolderName = '.team-keys'
$items = @(
    @{ Name = 'hubspot_key';      Env = 'TEAM_HUBSPOT_KEY';      What = 'HubSpot API key' },
    @{ Name = 'stripe_key';       Env = 'STRIPE_API_KEY';        What = 'Stripe restricted key' },
    @{ Name = 'aloware_token';    Env = 'TEAM_ALOWARE_TOKEN';    What = 'Aloware API token' },
    @{ Name = 'mighty_admin_key'; Env = $null;                   What = 'Mighty Networks Admin API key' },
    @{ Name = 'ghl_token';        Env = 'TEAM_GHL_TOKEN';        What = 'GoHighLevel token' },
    @{ Name = 'meta_token';       Env = 'TEAM_META_TOKEN';       What = 'Meta Graph API token' }
)
# -----------------------------------------------------------------------------------------

$dir = Join-Path $env:USERPROFILE $KeyFolderName

Write-Host "Key folder: $dir  (exists: $(Test-Path $dir))"
Write-Host "Values are never shown."
Write-Host ""
"{0,-18} {1,-12} {2}" -f 'NAME', 'WHERE', 'WHAT' | Write-Host
foreach ($i in $items) {
    $p = Join-Path $dir $i.Name
    $hasFile = (Test-Path $p) -and ((Get-Item $p).Length -gt 0)
    $hasEnv = $false
    if ($i.Env) {
        $hasEnv = -not [string]::IsNullOrEmpty([Environment]::GetEnvironmentVariable($i.Env, 'User'))
    }
    $where = if ($hasFile -and $hasEnv) { 'file + env' } elseif ($hasFile) { 'file' } elseif ($hasEnv) { 'env' } else { 'not set' }
    "{0,-18} {1,-12} {2}" -f $i.Name, $where, $i.What | Write-Host
}

Write-Host ""
$gh = Get-Command gh -ErrorAction SilentlyContinue
Write-Host ("GitHub CLI installed: " + [bool]$gh)
$claude = Get-Command claude -ErrorAction SilentlyContinue
Write-Host ("claude command on PATH: " + [bool]$claude)

# Warn if the folder would be synced or committed.
foreach ($bad in @('OneDrive', 'Dropbox', 'Google Drive', 'iCloud')) {
    if ($dir -like "*$bad*") { Write-Host "WARNING: $dir is inside $bad. Move it; keys must not sync." -ForegroundColor Red }
}
if (Test-Path (Join-Path $dir '.git')) { Write-Host "WARNING: $dir is a git repo. Keys must never be committed." -ForegroundColor Red }
