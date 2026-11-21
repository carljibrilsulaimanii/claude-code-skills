<#
  copy-team-key.ps1 -- team-claude-integrations-setup
  Author:  Jibril Sulaiman (with Claude Code)
  Date:    2026-11-21
  Lives:   skills/team-claude-integrations-setup/scripts/copy-team-key.ps1
  What:    Admin helper. Copies one key from %USERPROFILE%\.team-keys\ to the clipboard so
           you can paste it into its password-manager item, then clears the clipboard. It
           never prints the key, its length or any part of it.
  Why:     Moving existing keys into the password manager without the key ever appearing
           on screen, in a chat or in a log.

  Run it yourself, in your own PowerShell window (not through Claude).

  One key:
      & "<skill folder>\scripts\copy-team-key.ps1" -Name stripe_key

  Every key in order (Enter to copy, Enter again once saved; s skips, q stops):
      & "<skill folder>\scripts\copy-team-key.ps1"
#>

param(
    [ValidateSet('hubspot_key', 'stripe_key', 'aloware_token', 'ghl_token',
                 'mighty_admin_key', 'meta_token')]
    [string]$Name,

    # Seconds before the clipboard is cleared in single-key mode.
    [int]$ClearAfter = 45
)

# ---- config ----------------------------------------------------------------------------
$KeyFolderName = '.team-keys'
# Key file -> the password-manager item it goes into.
$items = [ordered]@{
    'hubspot_key'      = 'Claude - HubSpot API key'
    'stripe_key'       = 'Claude - Stripe restricted key'
    'aloware_token'    = 'Claude - Aloware API token'
    'ghl_token'        = 'Claude - GoHighLevel token'
    'mighty_admin_key' = 'Claude - Mighty Admin API key'
    'meta_token'       = 'Claude - Meta Graph token'
}
# -----------------------------------------------------------------------------------------

$ErrorActionPreference = 'Stop'
$dir = Join-Path $env:USERPROFILE $KeyFolderName

function Copy-KeyToClipboard([string]$keyName) {
    $path = Join-Path $dir $keyName
    if (-not (Test-Path $path)) {
        Write-Host "Not found: $path" -ForegroundColor Yellow
        return $false
    }
    $value = [IO.File]::ReadAllText($path).Trim()
    if ([string]::IsNullOrWhiteSpace($value)) {
        Write-Host "Empty file: $path" -ForegroundColor Yellow
        return $false
    }
    Set-Clipboard -Value $value
    $value = $null
    return $true
}

function Clear-KeyClipboard {
    Set-Clipboard -Value ' '
    Write-Host "Clipboard cleared." -ForegroundColor DarkGray
}

if ($Name) {
    if (Copy-KeyToClipboard $Name) {
        Write-Host ""
        Write-Host "Copied '$Name' to the clipboard." -ForegroundColor Green
        Write-Host "Paste it into the Password field of item: $($items[$Name])"
        Write-Host "The clipboard clears in $ClearAfter seconds (press Ctrl+C here to clear sooner)."
        try {
            for ($i = $ClearAfter; $i -gt 0; $i--) {
                Write-Host -NoNewline "`r$i seconds left   "
                Start-Sleep -Seconds 1
            }
            Write-Host ""
        }
        finally {
            Clear-KeyClipboard
        }
    }
}
else {
    Write-Host "Copies each key in turn. Nothing is ever shown on screen."
    Write-Host "For each one: open its item, press Enter here, paste into Password, Save, then press Enter here again."
    Write-Host "Type s then Enter to skip a key, q then Enter to stop."
    foreach ($keyName in $items.Keys) {
        Write-Host ""
        Write-Host "Next: $keyName  ->  item '$($items[$keyName])'" -ForegroundColor Cyan
        $answer = Read-Host "Press Enter to copy it"
        if ($answer -eq 'q') { break }
        if ($answer -eq 's') { continue }
        if (Copy-KeyToClipboard $keyName) {
            Write-Host "Copied. Paste it into the password manager and click Save." -ForegroundColor Green
            try {
                Read-Host "Press Enter once it is saved" | Out-Null
            }
            finally {
                Clear-KeyClipboard
            }
        }
    }
    Clear-KeyClipboard
    Write-Host "Done. If Windows clipboard history is on (Win+V), delete the key entries there too."
}
