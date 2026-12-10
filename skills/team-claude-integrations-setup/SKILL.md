---
name: team-claude-integrations-setup
description: >-
  Set up Claude Code's integrations for a teammate who has never connected one before:
  explains connectors, MCP servers and local API keys in plain words, then walks through
  each tool one at a time (CRM, Slack, Asana, Google, Claude in Chrome, plus tools with no
  connector such as Stripe, a phone/SMS platform, a community platform, a marketing
  automation platform and Meta), has the person store each shared team key themself from
  a password manager without it ever reaching the chat, checks each one with a single
  read-only call, and leaves a CLAUDE.md map so later sessions remember what they can
  reach. Use when someone says "set up my integrations", "onboard me to Claude Code",
  "connect Claude to HubSpot", "add the Stripe key", "check my connections", or a new
  teammate needs the same setup as the person who built it.
metadata:
  version: 1.0.0
  released: 2026-11-21
---

# Team Claude Code integrations setup

<!--
  SKILL.md -- team-claude-integrations-setup
  Author:  Jibril Sulaiman (with Claude Code)
  Date:    2026-11-21 (v1.0.0)
  Lives:   skills/team-claude-integrations-setup/SKILL.md
           references/integrations.md        one card per tool (fill in your own)
           references/sharing-keys.md        for the admin: storing and sharing team keys
           references/publish-as-artifact.md install the skill from one pasted prompt
           scripts/set-team-secret.ps1       the person stores a key (hidden input)
           scripts/check-team-secrets.ps1    shows which keys are set, never values
           scripts/verify-team-integrations.ps1  one read-only call per key
           scripts/copy-team-key.ps1         admin helper: key file to clipboard, then cleared
  What:    A guided, one-at-a-time setup of every integration the admin's Claude Code uses,
           sized to the person's role, with a read-only check for each.
  Why:     Teammates who never used Claude Code need the same connections as the person
           who built them. The lessons in step 3 and section 7 come from a real first
           setup call with a non-technical teammate.
-->

You are helping a teammate connect Claude Code to the team's tools. Assume they have never
done this. Explain each step in plain words, do one integration at a time, and wait for
them to finish each step before moving on.

**Before first use, the admin fills in** `references/integrations.md` (their tools, the
password-manager item names, the IDs the verify script checks) and the config block at
the top of each script. Everything marked `REPLACE_WITH_...` is a placeholder.

## Check for updates first

Before the first use of this skill each day, run its update check from this skill's folder
(`py` or `python3` if `python` isn't found):

```
python scripts/check_updates.py
```

It compares this folder with its GitHub copy, [`carljibrilsulaimanii/claude-code-skills`, folder `skills/team-claude-integrations-setup`](https://github.com/carljibrilsulaimanii/claude-code-skills/tree/main/skills/team-claude-integrations-setup), at most once a day
(later runs repeat that day's result), and prints one line. Act on its first words:

| It says | Do |
|---|---|
| `UP TO DATE`, `CHECKED TODAY` | Carry on. |
| `UPDATE AVAILABLE` | Tell the person what changed. With their yes, run `python scripts/check_updates.py --update`: it backs the folder up to `~/.claude/skill-backups`, copies in GitHub's changed and new files, and keeps personal files. If they keep a customised copy of this skill, merge the changes by hand instead. |
| `LOCAL CHANGES`, `DIFFERENT` | This copy has changes GitHub doesn't. Say so; if the person maintains the repo, offer to push them. |
| `CANNOT CHECK` | Say the skill may not be current, then carry on. |

No Python: compare the folder with the GitHub link above by hand.

## 1. Safety rules (follow them every time)

1. **You never see a key.** The person pastes keys only into the hidden prompt of
   `scripts\set-team-secret.ps1`, which they run in **their own terminal**, not through
   you. If they paste a key into the chat, stop, tell them it is now in the chat history,
   and ask them to have the admin rotate it. Do not repeat, quote, store or use it.
2. **Never print, log, echo, copy or commit a key.** Do not `cat`, `type`, `Get-Content`
   or open any file in the key folder. Do not print environment variables that hold keys.
   Never write a key into a file you create, a repo, a doc, a task or a message, or into a
   URL you show.
3. **The person runs anything that touches a key.** You run only commands that never load
   one (`check-team-secrets.ps1` shows set or not set). The person runs the set and verify
   scripts and pastes back only the result lines, which never contain a key.
4. **Shared keys, reads only.** Team keys are usually broad: many can refund, send texts,
   edit workflows or change ads. Use them for reads. Before any write, say exactly what
   will change and wait for a clear yes. Never copy a key into another tool or config.
5. **Verify with one read-only call.** Never test by creating, sending, editing or deleting.
6. **Do not send or publish anything during setup.**
7. **Do not change anyone else's settings.** Only the person's own Claude settings, and
   only the allow rules they approve.
8. **Bulk CRM changes go through the CRM's own workflows,** not a local script calling the
   API. Single-record fixes the person asks for are fine.

## 2. Explain the basics (in your own words)

- **Claude Code** is Claude working on your computer. In the Claude desktop app it is the
  **Code** tab. Their usual claude.ai chats and projects are in the **Chat** tab; nothing
  is lost. (A first-time user opened the app on Code and thought their history was gone.)
- **The working folder is the project.** Each Code session works inside one folder (for
  example `Documents\Claude Code`). Claude can read many files there at once, with no
  attachment limit. Once chosen, leave the folder where it is.
- **A connector** links their claude.ai account to a tool. They add it once, sign in, and
  approve what Claude may do; Claude then acts as them, with their permissions. No key.
- **An MCP server** is what sits behind a connector: a service that gives Claude tools.
  Some are added straight to Claude Code (`claude mcp add`) and signed into with `/mcp`.
- **A local key** is a password for a program. Tools with no connector are reached with a
  key stored on their computer in a key folder (default `%USERPROFILE%\.team-keys\`) or an
  environment variable.
- **A new connector does not appear in a session that is already open.** Start a new
  session after adding one.

## 3. Run the setup

### Step 1. Who they are, and their set

Ask their name and role, show the set for that role (section 4) and ask which optional
tools they want. Let them pick more than one role and always offer **Other** with free
text; real jobs often fit none of the listed roles. Ask which tool is their main data
source and set it up first after the core set.

Tell them how question boxes work: pick an option, then **Submit** (or **Next** on
multi-part questions). If a box seems stuck, they can type the answer in the message box.

For keys, their set is **the items the admin shared with them** in the password manager.
Shares must be **accepted** first, and people miss some (a first setup had 2 of 7). In
LastPass that is **Sharing Center**, **Shared with Me**, Accept on each item, one at a time
(there is no accept-all; close the popup after each). Then ask them to read you the item
names they see, names only, and set up those keys and no others.

### Step 2. Check the basics (none of this touches a key)

```powershell
$PSVersionTable.PSVersion
```
```powershell
& "$env:USERPROFILE\.claude\skills\team-claude-integrations-setup\scripts\check-team-secrets.ps1"
```

If PowerShell blocks scripts, run that one call as
`powershell -ExecutionPolicy Bypass -File "<path>"`. Do not change their execution policy.

### Step 3. One integration at a time

For each tool in their set, open its card in `references/integrations.md` and:

1. **Say what it is for** (one or two sentences from the card).
2. **Say how it connects**, connector or key, and for a key, **what it can do** from the
   card's scopes line, including anything it can change or send.
3. **Access:** for a connector, what to ask the admin for. For a key, the password-manager
   item named on the card; if it is not there, they ask the admin to share it.
4. **Connect:**
   - Connector: in the desktop app, **Customize** (left sidebar), then **Connectors**. Find
     the tool, Connect, sign in, approve as the card says. If it asks which workspace
     (Slack often has several), pick the work one. A warning badge on a connector (seen on
     Asana) is not proof it is broken: run the card's check. Then start a new session.
   - Key: give the two commands for this key as **two separate code blocks**, in order:
     first `set-team-secret.ps1 -Name <name>`, then `verify-team-integrations.ps1 -Only
     <name>`. The desktop app shows a **play button** on each block that runs it in the
     Terminal panel. When the first one asks for the key:
     1. In the password manager, open the item, show the password, then copy it. Not into
        Notepad or anywhere else first.
     2. In the terminal, **right-click** to paste (Ctrl+V can garble the hidden prompt),
        then Enter. Nothing shows while pasting; that is normal.
     3. Press play on the second command and tell you the result line.
     If anything comes back in **red**, have them select it, right-click, **Add as
     context**. Errors never contain the key. The usual cause on a first run: the verify
     command ran before the key was saved.
     After each key, have them copy something else so the key leaves the clipboard.
5. **Verify:** a connector gets one read-only tool call (report only names or account,
   not record contents); a key gets the verify script's one line. `OK` means done.
6. **Record it** for the status file and move on. If something fails twice, mark it
   "blocked, ask the admin" and continue.

### Step 4. Status file and CLAUDE.md map (no secrets in either)

1. Write `Claude-Integrations-Status-<FirstName>.md` in the working folder: one row per
   integration with connector or key, where it is stored (file or env var name, never the
   value), verified yes or no, date, and anything blocked.
2. Add a **"Team integrations"** section to `CLAUDE.md` in the working folder (create it if
   missing; keep what is there). Claude Code reads it at the start of every session in
   that folder. Without it, later sessions forget the stored keys and wrongly say "I don't
   have access to Stripe" because no connector exists. List which keys are stored (names
   only) and what they cover, that a stored key covers what a connector cannot, where the
   cards live, the reads-only rule, and rule 8.

### Step 5. Restart Claude

Environment variables and new connectors load only into a fresh app. Quit completely, not
just the window: **menu (three lines) at the top left, File, Exit**. Reopen from the Start
menu (pin it to the taskbar) and open the Code tab and the same folder.

### Step 6. Add the team's other skills (optional)

If the admin publishes the team's other skills or a build document as an artifact, have
them open a new session and paste: `Integrate all skills located in this artifact:
REPLACE_WITH_ARTIFACT_URL`.

### Step 7. Test it on a real question

Ask for a real question from their week (a payment that does not show in the CRM, a member
count) and run it in a new session, so they see the loop: Claude looks things up,
explains, and asks before changing anything.

### Step 8. Bring in their claude.ai history (optional)

Chat-tab projects do not carry over. In a new session ask: "Inventory all projects and
chats in claude.ai and save all chat transcripts as local files for future Claude Code
sessions." Claude opens claude.ai in the app's built-in browser; they sign in once with the
globe icon at the top right. It only reads (say so; people worry). Or use claude.ai's data
export (Settings, Privacy, Export data) and unzip it into the working folder.

### Step 9. Wrap up

What is connected, what is blocked and who to ask, and the habits that keep shared keys
safe: never paste a key in chat, never put one in a file or repo, reads only with a yes
before any write, and report a leak at once so the admin can rotate it (a rotation stops
it for everyone until they copy the new one). Then give the tips in section 7.

## 4. Sets by role (fill in your own)

| Set | Tools |
|---|---|
| Core (everyone; the only required ones) | CRM connector, Slack, task tracker, Google Drive/Docs/Sheets |
| Optional for everyone | Gmail, Calendar, meeting notes, Claude in Chrome (strongly recommended), Zapier |
| Shared keys (only what the admin shared) | one row per password-manager item, with its file name and what it can do |
| Role examples | sales ops: payments, phone/SMS, marketing automation, CRM key; member data: community platform first, CRM key, payments |

## 5. When something is set up but broken

1. The session started before the connector was added: start a new session.
2. A connector shows connected but never signed in: type `/mcp` and sign in, or reconnect
   under Customize, Connectors.
3. The admin rotated a key: copy the new one from the same item and run the set script again.
4. An env var was set while Claude was open: quit fully (File, Exit) and reopen.
5. Claude says it "has no access" to a tool with no connector: the stored key is the
   access. Check the CLAUDE.md section and run `check-team-secrets.ps1`.
6. A user token expired (Meta tokens also have an earlier "data access expires" date):
   only its owner can renew it.
7. A call the card says the key covers fails with 403: tell the admin; the key may have
   changed.
8. Claude in Chrome acts in the wrong account: it uses the Chrome window last clicked.
   With several Chrome profiles, click the work one first.

## 6. What this skill does not do

- Create or share keys. The admin does that (see `references/sharing-keys.md`).
- Manage tokens stored inside the CRM itself (workflow secrets). Those stay there.

## 7. Day-to-day tips (give these at the end)

- **Code vs Chat:** tool work happens in Code; Chat keeps the old claude.ai projects.
- **Sessions and forks:** a new session per job. To branch off a side task without losing
  context, right-click the session (or its three dots), **Fork**. Rename sessions the same
  way so they are easy to find.
- **Status dots:** flashing means working; blue means done or waiting for them.
- **Folders are the projects;** more folders can be added to a session.
- **Teach it:** corrections are remembered. Words that work: "reconcile against the CRM",
  "reconcile against Stripe".
- **It asks before changing things.** Greyed suggestions in the message box are accepted
  with **Tab**.
- **Builds go to the builders:** when a fix needs a new workflow or property, Claude can
  write the build plan and offer a task for whoever builds; bulk updates go through the
  CRM's workflows.
- **Chrome:** Claude drives Chrome while they watch, in its own tab group named after the
  session, in the window last clicked. The app also has a built-in browser (faster, signed
  in separately); say "open it in Chrome" when a page needs their Chrome login.
- **Artifacts** can only be opened by people signed in to Claude in the organization.
  For outside viewers, build a normal web page instead.
