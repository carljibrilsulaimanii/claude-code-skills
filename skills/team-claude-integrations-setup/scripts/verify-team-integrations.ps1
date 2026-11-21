<#
  verify-team-integrations.ps1 -- team-claude-integrations-setup
  Author:  Jibril Sulaiman (with Claude Code)
  Date:    2026-11-21
  Lives:   skills/team-claude-integrations-setup/scripts/verify-team-integrations.ps1
  What:    Makes one read-only API call per stored key and prints one result line each:
           OK, FAIL or SKIP, the HTTP status, and a harmless detail. It never prints a key,
           a request URL, a response body or an error message that could contain either.
  Why:     So a teammate can prove each key works and paste the result to Claude without
           the key ever reaching the chat.

  Fill in the config block first. Then run it yourself, in your own PowerShell window (it
  loads keys, so Claude should not):

      & "<skill folder>\scripts\verify-team-integrations.ps1"                  # every key that is set
      & "<skill folder>\scripts\verify-team-integrations.ps1" -Only stripe_key # just one

  Every call is a GET. Nothing is created, changed, sent or charged. The Mighty check
  uses one request from the network's monthly quota.
#>

param(
    [ValidateSet('hubspot_key', 'stripe_key', 'aloware_token', 'ghl_token',
                 'mighty_admin_key', 'meta_token')]
    [string]$Only
)

# ---- config: your account IDs (not secrets) -----------------------------------------------
$KeyFolderName     = '.team-keys'
$HubSpotPortalId   = 'REPLACE_WITH_PORTAL_ID'        # shown on the HubSpot check line
$MightyNetworkId   = 'REPLACE_WITH_NETWORK_ID'       # Mighty Networks Admin API network id
$GhlLocationId     = 'REPLACE_WITH_LOCATION_ID'      # GoHighLevel sub-account (location) id
$GhlLabel          = 'GoHighLevel'
$MetaAdAccountId   = 'REPLACE_WITH_AD_ACCOUNT_ID'    # digits only, without act_
$StripeEnvVar      = 'STRIPE_API_KEY'
# -----------------------------------------------------------------------------------------

[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$dir = Join-Path $env:USERPROFILE $KeyFolderName
$UA  = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'

function Test-Placeholder([string]$v) { return ($v -like 'REPLACE_WITH_*') }

function Get-TeamSecret([string]$name, [string]$envName) {
    if ($envName) {
        $v = [Environment]::GetEnvironmentVariable($envName, 'Process')
        if ([string]::IsNullOrEmpty($v)) { $v = [Environment]::GetEnvironmentVariable($envName, 'User') }
        if (-not [string]::IsNullOrEmpty($v)) { return $v.Trim() }
    }
    $p = Join-Path $dir $name
    if (Test-Path $p) {
        $v = [IO.File]::ReadAllText($p).Trim()
        if ($v) { return $v }
    }
    return $null
}

function Write-Result([string]$state, [string]$name, $code, [string]$detail) {
    $color = if ($state -eq 'OK') { 'Green' } elseif ($state -eq 'SKIP') { 'DarkGray' } else { 'Red' }
    Write-Host ("{0,-5} {1,-18} HTTP {2,-4} {3}" -f $state, $name, $code, $detail) -ForegroundColor $color
}

# GET with Invoke-WebRequest; returns @{Code=..; Body=..}. Never surfaces the exception text.
function Invoke-SafeGet([string]$url, [hashtable]$headers) {
    try {
        $r = Invoke-WebRequest -Uri $url -Headers $headers -UserAgent $UA -Method Get -UseBasicParsing -TimeoutSec 30
        return @{ Code = [int]$r.StatusCode; Body = $r.Content }
    }
    catch {
        $code = '---'
        try { $code = [int]$_.Exception.Response.StatusCode } catch { }
        return @{ Code = $code; Body = $null }
    }
}

function Get-Hint($code) {
    switch ($code) {
        401     { 'key is wrong, expired or rotated: copy it again from the password manager' }
        403     { 'key works but this call is not allowed: tell your admin' }
        404     { 'account or endpoint not found: check the config block' }
        429     { 'rate limited: wait a minute and try again' }
        default { 'no answer or unexpected status: check your internet, then ask your admin' }
    }
}

$checks = [ordered]@{

    'hubspot_key' = {
        $t = Get-TeamSecret 'hubspot_key' 'TEAM_HUBSPOT_KEY'
        if (-not $t) { return @('SKIP', '', 'not set') }
        $r = Invoke-SafeGet 'https://api.hubapi.com/account-info/v3/details' @{ Authorization = "Bearer $t" }
        $t = $null
        if ($r.Code -eq 200) {
            $portal = ($r.Body | ConvertFrom-Json).portalId
            $note = if ((Test-Placeholder $HubSpotPortalId) -or "$portal" -eq $HubSpotPortalId) { "portal $portal" } else { "portal $portal (expected ${HubSpotPortalId}: wrong portal)" }
            return @('OK', 200, $note)
        }
        return @('FAIL', $r.Code, (Get-Hint $r.Code))
    }

    'stripe_key' = {
        $t = Get-TeamSecret 'stripe_key' $StripeEnvVar
        if (-not $t) { return @('SKIP', '', 'not set') }
        $mode = if ($t -like 'rk_live_*') { 'live restricted key' } elseif ($t -like 'sk_live_*') { 'FULL secret key, a restricted one is safer' } elseif ($t -like '*_test_*') { 'TEST key, not live' } else { 'unknown key type' }
        $r = Invoke-SafeGet 'https://api.stripe.com/v1/payment_links?limit=1' @{ Authorization = "Bearer $t" }
        $t = $null
        if ($r.Code -eq 200) { return @('OK', 200, "$mode, payment links readable") }
        return @('FAIL', $r.Code, (Get-Hint $r.Code))
    }

    'aloware_token' = {
        $t = Get-TeamSecret 'aloware_token' 'TEAM_ALOWARE_TOKEN'
        if (-not $t) { return @('SKIP', '', 'not set') }
        # Aloware takes the token in the query string, so this URL is never printed.
        $r = Invoke-SafeGet ('https://app.aloware.io/api/v1/webhook/lines?api_token=' + [Uri]::EscapeDataString($t)) @{}
        $t = $null
        if ($r.Code -eq 200) { return @('OK', 200, 'lines readable') }
        return @('FAIL', $r.Code, (Get-Hint $r.Code))
    }

    'mighty_admin_key' = {
        if (Test-Placeholder $MightyNetworkId) { return @('SKIP', '', 'set $MightyNetworkId in the config block') }
        $t = Get-TeamSecret 'mighty_admin_key' $null
        if (-not $t) { return @('SKIP', '', 'not set') }
        $r = Invoke-SafeGet "https://api.mn.co/admin/v1/networks/$MightyNetworkId/members?per_page=1" @{ Authorization = "Bearer $t" }
        $t = $null
        if ($r.Code -eq 200) { return @('OK', 200, 'members readable (used 1 API request)') }
        return @('FAIL', $r.Code, (Get-Hint $r.Code))
    }

    'ghl_token' = {
        if (Test-Placeholder $GhlLocationId) { return @('SKIP', '', 'set $GhlLocationId in the config block') }
        $t = Get-TeamSecret 'ghl_token' 'TEAM_GHL_TOKEN'
        if (-not $t) { return @('SKIP', '', 'not set') }
        # GoHighLevel blocks non-browser clients (Cloudflare 1010), so this goes through
        # curl.exe with a browser User-Agent. The Authorization header is fed on stdin, so
        # the key is not on the command line.
        $curl = Get-Command curl.exe -ErrorAction SilentlyContinue
        if (-not $curl) { $t = $null; return @('FAIL', '---', 'curl.exe not found (it ships with Windows 10 and 11)') }
        $code = ("Authorization: Bearer $t" | & $curl.Source -s -o NUL -w '%{http_code}' -H '@-' `
            -H 'Version: 2021-07-28' -H 'Accept: application/json' -A $UA `
            "https://services.leadconnectorhq.com/locations/$GhlLocationId" 2>$null)
        $t = $null
        $code = [int]("0$code")
        if ($code -eq 200) { return @('OK', 200, "$GhlLabel location readable") }
        if ($code -eq 403) { return @('FAIL', 403, 'missing locations.readonly, or the token belongs to another sub-account') }
        return @('FAIL', $code, (Get-Hint $code))
    }

    'meta_token' = {
        if (Test-Placeholder $MetaAdAccountId) { return @('SKIP', '', 'set $MetaAdAccountId in the config block') }
        $t = Get-TeamSecret 'meta_token' 'TEAM_META_TOKEN'
        if (-not $t) { return @('SKIP', '', 'not set') }
        # Sent as a header, not in the URL.
        $r = Invoke-SafeGet "https://graph.facebook.com/v21.0/act_$MetaAdAccountId?fields=name,account_status" @{ Authorization = "Bearer $t" }
        $t = $null
        if ($r.Code -eq 200) { return @('OK', 200, 'ad account readable') }
        if ($r.Code -eq 400) { return @('FAIL', 400, 'Meta error, usually an expired token or expired data access') }
        return @('FAIL', $r.Code, (Get-Hint $r.Code))
    }
}

Write-Host "Read-only checks. Keys are never shown."
Write-Host ""
foreach ($name in $checks.Keys) {
    if ($Only -and $name -ne $Only) { continue }
    $res = & $checks[$name]
    Write-Result $res[0] $name $res[1] $res[2]
}
Write-Host ""
Write-Host "Paste only the result lines above to Claude."
