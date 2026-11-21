# Integration cards

<!--
  references/integrations.md -- team-claude-integrations-setup
  Author:  Jibril Sulaiman (with Claude Code)
  Date:    2026-11-21
  Lives:   skills/team-claude-integrations-setup/references/integrations.md
  What:    One card per tool. The examples are filled in for common tools; replace every
           REPLACE_WITH_... value and delete the cards you don't use.
  Why:     SKILL.md opens one card at a time, so a beginner only sees the step in front
           of them.
-->

Each card: what it is for, how it connects, what to ask the admin for, the real scopes,
where it is stored, and one read-only check.

## Routes at a glance

Connectors are only one route. In a typical small-business setup:

| Tool | Connector | Key on your computer | Your signed-in browser (Claude in Chrome) |
|---|---|---|---|
| HubSpot | everyday record work | exact date-range counts (search API), exports, workflow definitions | call transcripts, form definitions, page Head HTML |
| Stripe | none | everything | Dashboard settings, disputes |
| Phone/SMS platform (e.g. Aloware) | none | contacts, lines, communications | AI agent settings no API reaches |
| Community platform (e.g. Mighty Networks) | none | roster and plans | admin reports (engagement) |
| Marketing automation (e.g. GoHighLevel) | basic reads | search by tag, tags, workflows | workflow steps |
| Meta | often not enabled for your ad account | ads, ad sets, pixel stats | Events Manager exports |
| Slack, Asana, Google | everything | none | none |

## Connectors (sign in, no key)

How to add any connector: in the Claude desktop app click **Customize** in the left
sidebar, then **Connectors** (or https://claude.ai/settings/connectors). Find the tool,
**Connect**, sign in as yourself, approve what the card says, then start a new session. If
the tool is missing from the list, your organization has not enabled it.

### CRM (HubSpot example)
- **Consent:** approve the optional scopes too, at the edit level your role allows.
  "View-only" blocks every write. Custom objects only appear once optional scopes are on.
- **Check:** `get_user_details` returns your name and portal `REPLACE_WITH_PORTAL_ID`.
  `get_user_details` never lists custom objects; to see them, run
  `discover_hubspot_schema` with `GET_OBJECT_TYPES` and an empty filter.

### Slack
- **Consent:** default. If it asks which workspace, pick the work one, then **Open Claude**.
- **Check:** `slack_read_user_profile` with no user returns you. Never test by sending.

### Asana
- **Check:** `get_me` shows your name and the work workspace.

### Google Drive, Docs, Sheets
- **Check:** list one recent file. For full spreadsheet rows, download as CSV or xlsx;
  the plain read returns only a summary of the first rows.

### Claude in Chrome (strongly recommended)
- **Why:** much of the day-to-day work is Claude driving Chrome while you watch: admin
  reports no API returns, records the API cannot change, claude.ai history.
- **Install:** search "Claude Chrome extension", open the Chrome Web Store result, **Add to
  Chrome**, **Add extension**, sign in with your work Claude account, approve the team
  authorization.
- **Check:** ask Claude to list your open tabs.
- **Which window:** its own tab group, named after the session, in the Chrome window you
  last clicked. With several profiles, click the work one first.
- **Built-in browser vs Chrome:** the app's built-in browser (globe icon) is faster but
  signed in separately. Say "open it in Chrome" when a page needs your Chrome login.
- **Rules:** never let Claude close your Chrome window or sign you out; Claude never types
  passwords. Any session cookie a page uses stays inside the page and is never printed.

## Keys (shared by the admin through a password manager)

How to store any key:

1. **Accept the share** in the password manager (LastPass: Sharing Center, Shared with Me,
   Accept on each item, one at a time).
2. **Run the save command** (play button, or paste into your own PowerShell window, never
   the chat):
   ```powershell
   & "<skill>\scripts\set-team-secret.ps1" -Name <name>
   ```
3. **Paste the key:** open the item, show and copy the password, **right-click** in the
   terminal to paste, Enter. Nothing shows; that is normal.
4. Copy something else so the key leaves the clipboard.
5. **Run the check** and tell Claude the one result line:
   ```powershell
   & "<skill>\scripts\verify-team-integrations.ps1" -Only <name>
   ```
   Red text: select it, right-click, Add as context. Errors never contain the key.
6. If the card sets an environment variable, quit Claude fully (File, Exit) and reopen.

Keys are saved in `%USERPROFILE%\.team-keys\<name>`, readable only by your Windows user.
That folder must never be in a synced folder, a repo or a shared drive.

### HubSpot API key (`hubspot_key`)
- **Item:** REPLACE_WITH_ITEM_NAME (a HubSpot service key).
- **Used for:** what the connector can't do or gets wrong: exact date-range counts through
  the search API, large exports, full workflow definitions.
- **Scopes:** read them on the key's page in HubSpot and list them in the item's notes.
  Watch for scopes with no read-only version: `automation` (can edit and turn off
  workflows), `content`, `forms`, `transactional-email` (sends email),
  `communication_preferences.read_write` (changes subscription status).
- **Check:** `OK  hubspot_key  HTTP 200  portal <id>`.

### Stripe restricted key (`stripe_key`, env `STRIPE_API_KEY`)
- **Scopes:** open the key's **Edit** view (Developers, API keys) only to read it, then
  Cancel. A whole group set to Write (Core, Billing) means refunds, payouts and price
  changes. Prefer a team key with only the reads people need.
- **Gotcha:** search endpoints need the header `Stripe-Version: 2024-06-20` if the account's
  default API version is old.
- **Check:** `OK  stripe_key  HTTP 200  live restricted key, payment links readable`.

### Phone/SMS platform token, Aloware example (`aloware_token`)
- **Scopes:** none exist. One token per company reaches everything: contacts, calls,
  texts, sequences, credit-costing lookups. Reads only.
- **Gotcha:** GET calls put the token in the URL. Never print or paste a request URL.
- **Check:** `OK  aloware_token  HTTP 200  lines readable`.

### Community platform Admin API key, Mighty Networks example (`mighty_admin_key`)
- **Scopes:** none exist; the key only has a name. Full Admin API access.
- **Limits:** a monthly request quota shared by every key on the network.
- **What the API does not give:** a total member count (page with `per_page=100` and
  binary-search the last page, about 8 requests) and engagement (posts, comments,
  reactions, streaks, course progress). Engagement comes only from the admin member
  activity report, which Claude can download through Chrome and run on a schedule.
- **Check:** `OK  mighty_admin_key  HTTP 200  members readable` (costs one request).

### Marketing automation token, GoHighLevel example (`ghl_token`)
- **Scopes:** read the private integration's **Edit**, Scopes step (Cancel after). Many
  tokens are created with almost every scope, including sending messages and contract
  links and collecting payments.
- **Gotcha:** its API sits behind Cloudflare, which blocks Python's HTTP client (403,
  error 1010). Every call goes through `curl` with a browser User-Agent; the verify script
  does this.
- **Check:** `OK  ghl_token  HTTP 200  location readable`.

### Meta Graph token (`meta_token`)
- **Scopes:** a user token carries its creator's identity; `ads_management` can change and
  pause ads and budgets. Prefer an `ads_read`-only token for teammates.
- **Gotcha:** besides the token expiry there is an earlier "data access expires" date
  (Meta's Access Token Debugger shows both). After it, calls fail until the owner renews.
- **Check:** `OK  meta_token  HTTP 200  ad account readable`.
