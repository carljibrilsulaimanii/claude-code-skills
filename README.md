<!--
  README.md -- claude-code-skills
  Author:  Jibril Sulaiman
  Date:    2026-10-14 (updated 2026-11-18: hubspot-page-port added; 2026-11-19: pixel-perfect rule, contrast and spacing audits;
           2026-11-21: team-claude-integrations-setup added; 2026-11-25: share-skill added;
           2026-12-03: github-guide-repo repo ideas list)
  Lives:   Repo root (GitHub).
  What:    Claude Code skills for publishing integration guides, filing tasks,
           scanning Slack for technical issues and matching them to Asana,
           finding past chat sessions,
           setting up a teammate's Claude Code integrations with shared keys,
           sharing a skill with coworkers as a page that carries its files,
           checking funnels, reconciling ad-platform conversions against a CRM,
           auditing UTM attribution from ad click to purchase,
           handling and preventing Stripe disputes and chargebacks,
           running an ad pipeline from research to measurement,
           coaching a car purchase, building and growing a mobile app,
           and turning a TikTok or Instagram creator's posts into a skill.
  Why:     Each skill came out of repeated real work; written down once, Claude
           follows the same rules every time instead of being corrected again.
-->

# Claude Code skills

[Claude Code skills](https://docs.claude.com/en/docs/claude-code/skills) are folders
with a `SKILL.md` that Claude Code loads when a task matches the skill's description.
These are the ones I use most, with everything specific to my employer removed.

## Skills

| Skill | What it does |
|---|---|
| [`skills/github-guide-repo/`](skills/github-guide-repo/) | Builds a ranked list of repo ideas from your work records, inventories, code on disk, platform audit logs and chat history ([`find-guide-candidates.py`](skills/github-guide-repo/scripts/find-guide-candidates.py) ranks every Claude Code session, claude.ai chat or other assistant's export by build-and-ran evidence), then turns a picked integration into a public, sanitized GitHub guide repo: gathering the build chats, screenshots and live code, removing everything that identifies the employer, a click-by-click README standard, and scripts that check links and scan for leaks before the push |
| [`skills/asana-task/`](skills/asana-task/) | Writes Asana tasks a teammate can pick up cold: which project and owner, a fixed description layout with numbered steps and code blocks at the bottom, and the `html_notes` tags Asana accepts and rejects |
| [`skills/slack-issue-scan/`](skills/slack-issue-scan/) | Daily scan of your team's Slack for technical issues and anything tied to a CRM, platform or integration task: reads the channels where problems show up, matches each one to open Asana tasks, checks "it's fixed" claims against the live systems, proposes tasks for the gaps, and reports in five sections (broken now, gaps, done but still open, waiting on a decision, covered) |
| [`skills/search-chat-sessions/`](skills/search-chat-sessions/) | Finds the past Claude Code session where something was asked or decided: turns a half-remembered request into synonym word groups, searches every transcript record type (including messages sent mid-turn and artifact comments, which plain searches miss) with [`find_chat.py`](skills/search-chat-sessions/scripts/find_chat.py), then checks artifacts, claude.ai, Slack and meeting notes before reporting a miss |
| [`skills/team-claude-integrations-setup/`](skills/team-claude-integrations-setup/) | Walks a teammate who has never used Claude Code through connecting every tool the team uses, one at a time: connectors, Claude in Chrome, and shared API keys handed over through a password manager and pasted into a hidden prompt ([`set-team-secret.ps1`](skills/team-claude-integrations-setup/scripts/set-team-secret.ps1)) so the key never reaches the chat. Checks each one with a single read-only call ([`verify-team-integrations.ps1`](skills/team-claude-integrations-setup/scripts/verify-team-integrations.ps1)) and leaves a `CLAUDE.md` map so later sessions remember what they can reach. Includes an admin guide to reading each key's real scopes and sharing it, and how to install the skill from one pasted prompt. Lessons from a real first setup call are built in |
| [`skills/share-skill/`](skills/share-skill/) | Shares a Claude Code skill with coworkers inside your organization as a claude.ai artifact page that carries the skill's own files: the teammate copies one prompt into Claude Code, and their Claude fetches the files from the page and installs them, with a zip download as the fallback. [`build_share.py`](skills/share-skill/scripts/build_share.py) packages the skill, refuses to package a live key or token, flags personal paths and accounts (add yours to [`personal-patterns.txt`](skills/share-skill/personal-patterns.txt)), writes the install manifest and the page from [`page-template.html`](skills/share-skill/assets/page-template.html), and byte-compares the published files after upload |
| [`skills/hubspot-funnel-qa/`](skills/hubspot-funnel-qa/) | Builds, self-checks and audits HubSpot funnel pages against a spec doc: a 60-entry defect catalogue (clone residue, the hidden second module set, and build and port traps), a full checklist, Stripe payment-link checks, a domain check, rules for saving page edits without breaking the page, a multi-page console crawler with a desktop-vs-mobile diff, contrast and spacing audit scripts, and a page-by-page punch-list template |
| [`skills/hubspot-page-port/`](skills/hubspot-page-port/) | Ports, migrates or redesigns a page into HubSpot without losing its look: capture the source's backgrounds, fonts, accent words, bold phrases and capitalisation, build by script, and prove it pixel-perfect with a side-by-side compare that lists every difference a visitor would see, including moved blocks and missing photos or videos ([`port-compare.js`](skills/hubspot-page-port/scripts/port-compare.js), or [`page-snapshot.js`](skills/hubspot-page-port/scripts/page-snapshot.js) + [`port_diff.py`](skills/hubspot-page-port/scripts/port_diff.py) across sites) |
| [`skills/meta-pixel-crm-reconcile/`](skills/meta-pixel-crm-reconcile/) | Reconciles Meta pixel and Conversions API events with HubSpot records (Purchase vs succeeded payments, Lead vs registrations) using matched windows and a three-way comparison, and explains each gap: duplicate senders, browser vs server, inflated CRM records |
| [`skills/hubspot-stripe-utm-qa/`](skills/hubspot-stripe-utm-qa/) | Finds where a UTM was lost between the ad click and the purchase record in a HubSpot + Stripe setup, proves it with a test, and fixes it without overwriting real captures: what each first / last touch field should mean, eleven repeatable leak tests, a simulate-then-deploy playbook with the HubSpot UI and rate-limit traps, and a one-command live audit script ([`utm_audit.py`](skills/hubspot-stripe-utm-qa/scripts/utm_audit.py)) |
| [`skills/stripe-chargebacks/`](skills/stripe-chargebacks/) | Handles Stripe disputes and chargebacks end to end: lists open disputes by deadline ([`list-disputes.mjs`](skills/stripe-chargebacks/scripts/list-disputes.mjs)), pulls one dispute's Stripe facts onto a page ([`dispute-packet.mjs`](skills/stripe-chargebacks/scripts/dispute-packet.mjs)), decides fight vs accept vs refund on the fee math, lists the evidence for each Visa, Mastercard and Amex reason code and product type, writes the one-page response, and covers prevention (Radar rules, 3D Secure, early fraud warnings, dispute alerts) and account health (Visa VAMP, Mastercard programs, reserves, closures). Built from Stripe's docs, 30 videos (21 on Stripe disputes, account reviews or Radar, 9 on card chargebacks in general) and 44 Reddit threads. Both scripts are read-only |
| [`skills/ad-creation-management/`](skills/ad-creation-management/) | Runs one offer's paid-social ads through five gated stages that share one Campaign Blueprint: research and positioning into a 50-angle Creative Mosaic, writing hooks, copy and scripts, making static and video creative, launching on Meta (delivery statuses, learning phase, the optimization-event fields people misread), and measuring on purchases rather than leads so the results pick the next round's angles |
| [`skills/car-buying-coach/`](skills/car-buying-coach/) | Coaches you through buying or leasing a car one decision at a time and drafts the texts and emails you send dealerships: getting quotes, out-the-door pricing, financing and F&I add-ons, trade-ins and dealer tactics. Distilled from about 1,400 videos by a former dealership salesperson and finance manager (see [`pipelines/tiktok-to-skill/`](pipelines/tiktok-to-skill/)) |
| [`skills/tiktok-ig-to-skill/`](skills/tiktok-ig-to-skill/) | Turns a TikTok or Instagram creator's posts into a Claude skill, the same way car-buying-coach was built: downloads the whole profile (yt-dlp for TikTok, gallery-dl for Instagram), transcribes it locally ([`transcribe_all.py`](skills/tiktok-ig-to-skill/scripts/transcribe_all.py)), slices the corpus evenly across the timeline for parallel distilling ([`slice_corpus.py`](skills/tiktok-ig-to-skill/scripts/slice_corpus.py)), writes the skill from a proven skeleton, and packages it for upload ([`package_skill.py`](skills/tiktok-ig-to-skill/scripts/package_skill.py)) |
| [`skills/indie-app-playbook/`](skills/indie-app-playbook/) | Situation-by-situation guidance for a solo developer building a mobile app with AI: picking a proven idea, the stack and the two bugs AI agents quietly add, getting through App Store review, downloads without paid ads (ASO, localization, reviews, SEO pages, showing up in AI answers), the Promise → Quiz → Plan → Paywall onboarding flow, design fixes, and teardowns of how big apps make money, with which parts are fair to borrow. Built from an indie developer's TikTok and Instagram videos with tiktok-ig-to-skill |

## Use a skill in claude.ai and the phone app

[`bundles/`](bundles/) has skills zipped for upload:
[`car-buying-coach.skill`](bundles/car-buying-coach.skill),
[`indie-app-playbook.skill`](bundles/indie-app-playbook.skill),
[`stripe-chargebacks.skill`](bundles/stripe-chargebacks.skill) and
[`tiktok-ig-to-skill.skill`](bundles/tiktok-ig-to-skill.skill). In claude.ai go to
**Settings** → **Capabilities** → **Skills** → **Upload skill**, pick the file, and
turn it on. It then works on the web, desktop and mobile apps under the same account.

tiktok-ig-to-skill downloads and transcribes on your own computer, so run it in
Claude Code. In claude.ai and on the phone it can still plan the build and write the
skill from transcripts you upload.

## Build a skill from a creator's videos

Use [`skills/tiktok-ig-to-skill/`](skills/tiktok-ig-to-skill/): ask Claude Code to
"make a skill from @handle's TikToks" and it runs every step.
[`pipelines/tiktok-to-skill/`](pipelines/tiktok-to-skill/) is the original manual
write-up of how the car buying coach was made: download a whole TikTok profile with
yt-dlp, transcribe every clip locally with faster-whisper
([`transcribe_all.py`](pipelines/tiktok-to-skill/transcribe_all.py)), then have Claude
distill the transcripts into a skill. The videos and transcripts
are not in this repo.

## Install

Copy a skill folder into your user skills folder (all projects) or a project's
`.claude/skills/` folder (that project only).

macOS or Linux:

```bash
cp -r skills/github-guide-repo ~/.claude/skills/
```

Windows (PowerShell):

```powershell
Copy-Item -Recurse skills\github-guide-repo "$HOME\.claude\skills\"
```

Start a new Claude Code session. Ask for the task in plain words ("make a guide repo for
the Stripe webhook integration") and the skill loads itself, or call it by name with
`/github-guide-repo`.

## Set up github-guide-repo

1. Fill in the table in section 0 of [`SKILL.md`](skills/github-guide-repo/SKILL.md):
   your GitHub user, guides folder, repo list and author credit.
2. Copy [`denylist.example.txt`](skills/github-guide-repo/scripts/denylist.example.txt)
   to a private place such as `~/.config/guide-denylist.txt` and replace the examples
   with your employer's names, domains, account ids and teammates. Never commit the
   filled-in copy.
3. Set these before running
   [`sanitize-scan.sh`](skills/github-guide-repo/scripts/sanitize-scan.sh):

   ```bash
   export GUIDE_DENYLIST=~/.config/guide-denylist.txt
   export GUIDE_AUTHOR='your name|yoursurname'
   export GUIDE_GITHUB_USER=your-github-user
   ```

The scripts need Bash (Git Bash on Windows) and Python 3.

## Set up stripe-chargebacks

The skill's advice works anywhere, including claude.ai. The two scripts run in Claude Code
and need:

| Need | Why | Check |
|---|---|---|
| Node.js 18 or newer | The scripts use the built-in `fetch` | `node --version` |
| A Stripe **restricted** key with read access to Disputes, Charges, Customers and PaymentIntents | Pulls disputes and charge facts; the scripts only send GET requests and never submit, accept or refund | Stripe Dashboard > Developers > API keys > Create restricted key |
| The key in the `STRIPE_LIVE_KEY` environment variable | Keeps the key out of the files and out of Claude's context | `node skills/stripe-chargebacks/scripts/list-disputes.mjs` prints your open disputes |

Runs [`list-disputes.mjs`](skills/stripe-chargebacks/scripts/list-disputes.mjs) and
[`dispute-packet.mjs`](skills/stripe-chargebacks/scripts/dispute-packet.mjs).

To add facts about your own business (what you sell, where proof of delivery lives, your
Stripe settings), create `references/your-business.md` in your copy of the skill and add
a row for it to the table in its `SKILL.md`. Keep that file out of any public repo.

## Set up team-claude-integrations-setup

Runs in the Claude desktop app's Code tab on Windows (the scripts are PowerShell 5.1 or
newer).

| Need | Why | Check |
|---|---|---|
| Claude desktop app, Code tab, with a working folder chosen | The skill runs there and writes a `CLAUDE.md` map into that folder | The Code tab opens a session in your folder |
| A password manager the admin shares items from (LastPass free works, item by item) | Keys reach teammates only through it | The teammate sees the shared items after accepting them |
| Your tools' connectors enabled for your claude.ai organization | Connectors need no key | Customize, Connectors lists them |
| Claude in Chrome extension (recommended) | Pages no API or connector reaches | Claude can list your open tabs |
| `curl.exe` (ships with Windows 10 and 11) | The GoHighLevel check must go through curl | `curl.exe --version` |

Before first use, the admin:

1. Fills in the cards in [`integrations.md`](skills/team-claude-integrations-setup/references/integrations.md)
   and the role sets in [`SKILL.md`](skills/team-claude-integrations-setup/SKILL.md).
2. Sets the account ids (not secrets) in the config block of
   [`verify-team-integrations.ps1`](skills/team-claude-integrations-setup/scripts/verify-team-integrations.ps1).
3. Puts each key in the password manager with its real scopes in the notes, following
   [`sharing-keys.md`](skills/team-claude-integrations-setup/references/sharing-keys.md)
   (the admin helper [`copy-team-key.ps1`](skills/team-claude-integrations-setup/scripts/copy-team-key.ps1)
   copies a key file to the clipboard without showing it).
4. Optionally publishes the skill as a claude.ai artifact so teammates install it by
   pasting one prompt: [`publish-as-artifact.md`](skills/team-claude-integrations-setup/references/publish-as-artifact.md).

[`check-team-secrets.ps1`](skills/team-claude-integrations-setup/scripts/check-team-secrets.ps1)
is the only script Claude runs itself; it shows which keys are set, never their values.

## Scripts (github-guide-repo)

| Script | What it checks |
|---|---|
| [`sanitize-scan.sh`](skills/github-guide-repo/scripts/sanitize-scan.sh) | Denylist names, the author's name outside credit lines, secrets and tokens, long numeric ids, real emails and phones, every domain, and unpushed commits |
| [`link-check.py`](skills/github-guide-repo/scripts/link-check.py) | Repo file paths named in a README without a link; `--fix` adds the links |
| [`step-link-audit.py`](skills/github-guide-repo/scripts/step-link-audit.py) | Code files that a setup step uses without linking |
| [`series-links.py`](skills/github-guide-repo/scripts/series-links.py) | Rewrites one shared "Related repos" table across a series of repos from a JSON config |

---

Built by [Jibril Sulaiman](https://github.com/carljibrilsulaimanii).
