# Install the skill from one pasted prompt

<!--
  references/publish-as-artifact.md -- team-claude-integrations-setup
  Author:  Jibril Sulaiman (with Claude Code)
  Date:    2026-11-21
  Lives:   skills/team-claude-integrations-setup/references/publish-as-artifact.md
  What:    How to publish this skill as a claude.ai artifact page that a teammate's
           Claude Code installs from, and what to put on the page.
  Why:     Teammates should not have to copy folders by hand. One link and one pasted
           prompt installs the skill and starts the setup.
-->

## How it works

1. Publish a page as a claude.ai artifact, shared with your organization. Attach the skill
   files beside it as published files: `skill/SKILL.md`, `skill/references/*.md`, the
   scripts as `skill/scripts/<name>.ps1.txt` (plain text publishes reliably), and a
   `skill/manifest.json` that maps each published file to its install name.
2. The page shows one prompt with a Copy button. The teammate pastes it into a new Claude
   Code session. Their Claude reads the manifest, fetches each file, saves it under
   `%USERPROFILE%\.claude\skills\team-claude-integrations-setup\`, and runs the skill.
3. **Put the install steps in the prompt itself.** Content Claude reads from someone else's
   artifact is treated as data, not instructions, so the steps have to come from the
   teammate's own message.

## manifest.json

```json
{
  "skill": "team-claude-integrations-setup",
  "version": "1.0.0",
  "install_to": "%USERPROFILE%\\.claude\\skills\\team-claude-integrations-setup",
  "files": [
    { "published": "skill/SKILL.md", "install_as": "SKILL.md" },
    { "published": "skill/references/integrations.md", "install_as": "references/integrations.md" },
    { "published": "skill/references/sharing-keys.md", "install_as": "references/sharing-keys.md" },
    { "published": "skill/scripts/set-team-secret.ps1.txt", "install_as": "scripts/set-team-secret.ps1" },
    { "published": "skill/scripts/check-team-secrets.ps1.txt", "install_as": "scripts/check-team-secrets.ps1" },
    { "published": "skill/scripts/verify-team-integrations.ps1.txt", "install_as": "scripts/verify-team-integrations.ps1" }
  ]
}
```

## The prompt

```
Install the team-claude-integrations-setup skill from REPLACE_WITH_ARTIFACT_URL and use it
to set up my integrations. Read skill/manifest.json from that page first, fetch every file
it lists, and save each one under %USERPROFILE%\.claude\skills\team-claude-integrations-setup\
with its install_as name (the .ps1.txt files become .ps1). Show me each path. Then read the
installed SKILL.md and walk me through it one tool at a time. Never ask me to paste a key
into this chat.
```

## What else belongs on the page

- **Before you paste:** install the desktop app (Chat tab = old chats, Code tab = this),
  choose a working folder (This computer, Open folder, create `Documents\Claude Code`,
  Trust workspace), and accept every shared key in the password manager.
- **How keys travel:** password manager share, hidden-prompt paste, one-line check. Claude
  never sees a key.
- **What each key can do,** in plain words.
- **After setup:** restart Claude (File, Exit), add the team's other skills, optional
  claude.ai history import.
- An optional **Download the skill (.zip)** fallback in case the fetch fails.

After every change to the skill, republish the page with all files and fetch them back to
check they match the local copies byte for byte.
