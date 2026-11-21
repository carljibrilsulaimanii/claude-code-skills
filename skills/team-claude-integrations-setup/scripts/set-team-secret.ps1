<#
  set-team-secret.ps1 -- team-claude-integrations-setup
  Author:  Jibril Sulaiman (with Claude Code)
  Date:    2026-11-21
  Lives:   skills/team-claude-integrations-setup/scripts/set-team-secret.ps1
  What:    Saves one API key into %USERPROFILE%\.team-keys\<name>, readable only by your
           Windows user. For stripe_key it also sets the Windows user environment variable
           STRIPE_API_KEY.
  Why:     So a key goes from the password manager to your computer without ever being
           typed into a chat, shown on screen, written to a log or saved in a repo.

  Run it yourself, in your own PowerShell window (not through Claude):

      & "<skill folder>\scripts\set-team-secret.ps1" -Name hubspot_key

  It asks for the key with hidden typing. Paste it (right-click) and press Enter. Running
  it again replaces the old key. It never prints the key, its length or any part of it.
#>

param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('hubspot_key', 'stripe_key', 'aloware_token', 'ghl_token',
                 'mighty_admin_key', 'meta_token')]
    [string]$Name
)

# ---- config ----------------------------------------------------------------------------
$KeyFolderName = '.team-keys'        # folder under your user profile that holds the keys
$StripeEnvVar  = 'STRIPE_API_KEY'    # env var your scripts read the Stripe key from
# -----------------------------------------------------------------------------------------

$ErrorActionPreference = 'Stop'

$dir  = Join-Path $env:USERPROFILE $KeyFolderName
$path = Join-Path $dir $Name

# Refuse a key folder that sits inside a synced or shared location.
foreach ($bad in @('OneDrive', 'Dropbox', 'Google Drive', 'iCloud')) {
    if ($dir -like "*$bad*") {
        Write-Host "Stopped: $dir is inside $bad. Keys must not live in a synced folder." -ForegroundColor Red
        exit 1
    }
}

if (-not (Test-Path $dir)) {
    New-Item -ItemType Directory -Path $dir | Out-Null
    Write-Host "Created $dir"
}

Write-Host ""
Write-Host "Paste the key for '$Name' and press Enter. Nothing will show while you paste."
$secure = Read-Host -AsSecureString "Key"

$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
try {
    $plain = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($bstr).Trim()
}
finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
}

if ([string]::IsNullOrWhiteSpace($plain)) {
    Write-Host "Nothing was pasted. No change made." -ForegroundColor Yellow
    exit 1
}

# Light shape checks, so an obvious wrong paste is caught. They never print the value.
$warn = $null
switch ($Name) {
    'hubspot_key' { if ($plain -notlike 'pat-*') { $warn = 'HubSpot keys usually start with pat-' } }
    'stripe_key'  {
        if ($plain -like 'sk_live_*') { $warn = 'This looks like a full secret key (sk_live_). A restricted key (rk_live_) is safer to share.' }
        elseif ($plain -notlike 'rk_live_*') { $warn = 'Stripe restricted live keys start with rk_live_' }
    }
    'ghl_token'   { if ($plain -notlike 'pit-*') { $warn = 'GoHighLevel private integration tokens start with pit-' } }
    'meta_token'  { if ($plain -notlike 'EA*')   { $warn = 'Meta tokens usually start with EA' } }
}
if ($warn) {
    Write-Host "Check: $warn" -ForegroundColor Yellow
    $go = Read-Host "Save it anyway? (y/n)"
    if ($go -ne 'y') { Write-Host "Not saved."; $plain = $null; exit 1 }
}

# Write the file with no trailing newline, then lock it to this Windows user only.
[IO.File]::WriteAllText($path, $plain, (New-Object Text.UTF8Encoding($false)))
$me = [Security.Principal.WindowsIdentity]::GetCurrent().Name
icacls $path /inheritance:r /grant:r "${me}:(R,W)" | Out-Null
Write-Host "Saved to $path (only $me can read it)." -ForegroundColor Green

if ($Name -eq 'stripe_key') {
    [Environment]::SetEnvironmentVariable($StripeEnvVar, $plain, 'User')
    Write-Host "Set the Windows user environment variable $StripeEnvVar." -ForegroundColor Green
    Write-Host "Quit the Claude app fully (File, Exit) and reopen it so it sees the new value."
}

$plain = $null
[GC]::Collect()

Write-Host ""
Write-Host "Next: run verify-team-integrations.ps1 -Only $Name and tell Claude the one result line."
Write-Host "Copy something else now so the key leaves your clipboard. The key stays in the password manager."
