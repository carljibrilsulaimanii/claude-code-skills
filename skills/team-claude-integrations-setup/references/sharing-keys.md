# For the admin: storing and sharing team keys

<!--
  references/sharing-keys.md -- team-claude-integrations-setup
  Author:  Jibril Sulaiman (with Claude Code)
  Date:    2026-11-21
  Lives:   skills/team-claude-integrations-setup/references/sharing-keys.md
  What:    How the admin puts existing keys into a password manager, documents their real
           scopes, shares them, and rotates them.
  Why:     Keys reach teammates through the password manager only, never chat or email,
           and each person should know what a key can do before using it.
-->

## 1. One item per key, in one folder

In the password manager make a folder (for example "Claude Keys") and one **Password**
item per key:

| Field | Value |
|---|---|
| Name | `Claude - <Tool> <key type>` |
| URL | the tool's page for that exact key (so anyone can check its scopes) |
| Username | the key's file name on disk (`hubspot_key`, `stripe_key`, ...) |
| Password | the key itself, pasted by you |
| Notes | the scopes (below), how to store it, "reads only", who to tell if it leaks |

Turn **Autofill off** on each item (Advanced settings), or the password manager will try
to fill the tool's login page with an API key.

Browsers autofill new items with your email and a saved password. Clear both before
pasting the key.

## 2. Read the real scopes from the tool, not from memory

Open each key's page and copy what it can do into the notes:

- **HubSpot:** Settings, service keys, the key: full scope list on the page.
- **Stripe:** Developers, API keys, the key's menu, **Edit**. Read each group's
  None/Read/Write setting, then **Cancel**. Write on a whole group covers everything in it.
- **GoHighLevel:** Settings, Private Integrations, the integration's menu, **Edit**, then
  the **Scopes** step. Read, then **Cancel**.
- **Mighty Networks:** Admin, Integrations, Admin API: keys have names only, no scopes.
- **Aloware:** Integrations, API token: one token, no scopes.
- **Meta:** check `/me/permissions` with the token (prints permission names only) or the
  Access Token Debugger, and note both expiry dates.

Never click Save, Rotate, Revoke or Generate while reading.

## 3. Copy the key into the item without showing it

Use `scripts/copy-team-key.ps1` in your own terminal: it copies a key file to the
clipboard without printing it and clears the clipboard afterwards.

```powershell
& "<skill>\scripts\copy-team-key.ps1" -Name stripe_key
```

To check a key file matches the key the tool shows (most tools show the first and last
few characters), print only True or False:

```powershell
$t=(Get-Content "$env:USERPROFILE\.team-keys\stripe_key" -Raw).Trim(); $t.StartsWith('REPLACE_START') -and $t.EndsWith('REPLACE_END'); $t=$null
```

## 4. Share each item

On a free LastPass plan there are no shared folders: share item by item. Hover the item,
share icon, recipient's work email, tick **Allow Recipient to View Password** (without it
they cannot copy the key), Share. The recipient accepts it under Sharing Center, Shared
with Me. Check Sharing Center, Shared with Others, for the pending list.

## 5. Rotate

Make the new key in the tool, update the item's password (shares follow it), store your
own copy with the set script, and tell everyone it is shared with to run the set script
again. A shared key stops for everyone at once when it is rotated.
