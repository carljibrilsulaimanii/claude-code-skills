r"""
find-guide-candidates.py
Author:  Jibril Sulaiman (with Claude Code)
Date:    2026-12-03 (ET)
Deploy:  Part of the github-guide-repo skill (scripts/). Run with Python 3:
           python -I find-guide-candidates.py [--corpus corpus.jsonl] [--claude-ai-cache cache.sqlite ...]
                 [--no-collector] [--since YYYY-MM-DD] [--top 40] [--out candidates.md]
                 [--doc-rows draft-rows.md] [--guides <guides folder>] [--ideas <ideas doc>]
                 [--work-root <folder> ...]
What:    The chat-history source for step 0 of the skill (building the repo ideas list). Ranks
         every conversation it can find (Claude Code sessions on this computer, claude.ai chats
         when a connector cache exists, or any chat export given as --corpus) by how likely it
         holds an integration the user BUILT AND RAN that could become a public guide repo.
         Groups continued sessions, scores build evidence (code files written, API and workflow
         work, scripts run) and run evidence ("it works", "live", "turned on", tests), drops
         personal and Q&A-only conversations, and flags conversations already covered by a
         published repo or an ideas-doc row. --doc-rows drafts rows in the ideas doc's
         "Ranked candidates" format.
Why:     Guide ideas used to come only from reports, memory and chat titles, so builds done in
         claude.ai, or in long-forgotten Code sessions, never became guides. It shortlists only:
         every candidate still goes through "prove it ran", "confirm who built it" and the
         sanitize steps before anything is written.

Sources (all optional; the script uses whatever is present and reports what it skipped):
  1. --corpus <file.jsonl>: any export, one conversation per line, in the capabilities-matrix
     corpus shape (source, title, last, user_turns[{text}], files_written, commands, tools, link).
     This is the way in for another assistant's history.
  2. The capabilities-matrix skill's collect.py, if installed: reads Claude Code transcripts and
     every claude.ai connector cache it is configured for.
  3. Built-in reader (no other skill needed): Claude Code transcripts under ~/.claude/projects,
     plus any claude.ai connector cache passed with --claude-ai-cache.
  No claude.ai connector or claude.ai history is required. Never reads cookies, .env files or tokens.
"""
import argparse, glob, json, os, re, sqlite3, subprocess, sys, tempfile
from collections import Counter, defaultdict

BS = "\\"
HOME = os.path.expanduser("~")
COLLECT = os.path.join(HOME, ".claude", "skills", "capabilities-matrix", "scripts", "collect.py")
PROJECTS = os.path.join(HOME, ".claude", "projects")
# Defaults match the skill's "Set up once" table; override with --guides / --ideas / --work-root.
GUIDES = os.path.join(HOME, "github-guides")
IDEAS = os.path.join(HOME, "github-guides", "repo-ideas.md")
WORK_ROOTS = []  # folders the user keeps project code in; set by --work-root

CODE_EXT = re.compile(r"\.(js|mjs|cjs|ts|gs|py|html|css|json|sh|ps1|sql|liquid|hubl)$", re.I)
BUILD = re.compile(r"custom code|coded action|workflow|webhook|\bapi\b|integration|module|apps ?script|"
                   r"\bscript\b|sync|automation|\bzap\b|endpoint|custom object|\bcapi\b|bridge|router|"
                   r"backfill|mcp|oauth|token|payment link|order form|redirect|snippet|cron|trigger", re.I)
RAN = re.compile(r"\b(it works|works now|working now|tested|test passed|is live|went live|live now|"
                 r"published|turned on|turn(ed)? it on|deployed|success(ful)?|enrolled|fired|"
                 r"pushed|verified|confirmed working)\b", re.I)
REPORT_ONLY = re.compile(r"how many|report|reconcile|count|cpl|roas|spend|draft (a )?(message|reply)", re.I)
PERSONAL = re.compile(r"resume|cover letter|health insurance|dealership|car (purchase|deal)|mortgage|"
                      r"dentist|recipe|workout|dating|tax return", re.I)
PLATFORMS = {"HubSpot": r"hubspot|\bhubl\b", "Stripe": r"stripe|payment link", "Meta Ads": r"\bmeta\b|facebook|capi",
             "Google Ads": r"google ads|gclid", "GoHighLevel": r"\bghl\b|gohighlevel|highlevel",
             "Aloware": r"aloware", "Mighty Networks": r"mighty", "Apps Script": r"apps ?script|\.gs\b",
             "Zapier / Make": r"zapier|\bzap\b|make\.com", "Twilio / SMS": r"twilio|slicktext|\bsms\b"}
# Words too common to tell one integration from another; left out of the "covered" match.
STOP = set("""the and for with from into using via of to in on hubspot claude code chat guide repo
api ads access without sync integration integrations setup set mcp custom server side data
update updates fix fixes new build page pages workflow workflows meta google stripe ghl
gohighlevel aloware mighty networks fork session plan plans report process doc docs
review skill""".split())


def tokens(text):
    return {w for w in re.findall(r"[a-z0-9]+", (text or "").lower()) if len(w) > 2 and w not in STOP}


def platforms_of(text):
    return {name: 1 for name, rx in PLATFORMS.items() if re.search(rx, text, re.I)}


def read_code_sessions(since):
    """Built-in reader for Claude Code transcripts: typed asks, files written, commands run."""
    rows = []
    for path in glob.glob(os.path.join(PROJECTS, "*", "*.jsonl")):
        asks, files, cmds, title, last = [], Counter(), Counter(), "", ""
        try:
            for line in open(path, encoding="utf-8", errors="replace"):
                try:
                    j = json.loads(line)
                except ValueError:
                    continue
                last = j.get("timestamp") or last
                if j.get("type") == "summary" and j.get("summary"):
                    title = title or j["summary"]
                m = j.get("message") or {}
                c = m.get("content")
                if m.get("role") == "user" and j.get("type") == "user":
                    t = c if isinstance(c, str) else " ".join(
                        x.get("text", "") for x in (c or []) if isinstance(x, dict) and x.get("type") == "text")
                    t = " ".join(t.split())
                    if t and not t.startswith(("<", "This session is being continued", "Base directory")):
                        asks.append(t[:350])
                elif isinstance(c, list):
                    for x in c:
                        if isinstance(x, dict) and x.get("type") == "tool_use":
                            inp = x.get("input") or {}
                            if inp.get("file_path") and x.get("name") in ("Write", "Edit", "NotebookEdit"):
                                files[str(inp["file_path"]).replace("\\", "/")] += 1
                            if isinstance(inp.get("command"), str) and inp["command"].split():
                                cmds[inp["command"].split()[0]] += 1
        except OSError:
            continue
        if not asks or (since and last[:10] < since):
            continue
        text = " ".join(asks)
        folder = os.path.basename(os.path.dirname(path))
        rows.append({"source": "claude-code", "account": folder,
                     "title": title or asks[0][:80], "last": last[:19], "n_user_turns": len(asks),
                     "user_turns": [{"text": a} for a in asks], "claude_last": "",
                     "files_written": [f for f, _ in files.most_common(30)],
                     "commands": dict(cmds.most_common(15)), "tools": {},
                     "platforms": platforms_of(text + " " + " ".join(files)),
                     "personal": bool(PERSONAL.search(text[:5000])),
                     "link": f"session {os.path.basename(path)[:-6]} in {folder}"})
    return rows


def read_claude_ai_cache(path, since):
    """Built-in reader for a claude.ai connector cache (cache.sqlite, filled by sync_chats)."""
    rows = []
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    for uuid, name, updated, body in con.execute("SELECT uuid, name, updated_at, body FROM chats"):
        if since and (updated or "")[:10] < since:
            continue
        parts = re.split(r"(?:^|\n\n)(USER|CLAUDE): ", body or "")
        turns = list(zip(parts[1::2], parts[2::2]))
        asks = list(dict.fromkeys(" ".join(t.split())[:350] for w, t in turns if w == "USER" and t.strip()))
        if not asks:
            continue
        text = " ".join(asks)
        tail = next((t for w, t in reversed(turns) if w == "CLAUDE"), "")
        rows.append({"source": "claude.ai", "account": os.path.basename(os.path.dirname(path)),
                     "title": name or asks[0][:80], "last": (updated or "")[:19], "n_user_turns": len(asks),
                     "user_turns": [{"text": a} for a in asks], "claude_last": " ".join(tail.split())[-450:],
                     "files_written": [], "commands": {},
                     "tools": dict(Counter(re.findall(r"\[tool_use ([\w:.\-]+)", body or "")).most_common(25)),
                     "platforms": platforms_of(text + " " + (name or "")),
                     "personal": bool(PERSONAL.search(text[:5000] + " " + (name or ""))),
                     "link": f"https://claude.ai/chat/{uuid}"})
    return rows


def load_corpus(path, since, caches, use_collector):
    """Returns (rows, notes on which sources were read and which were skipped)."""
    notes = []
    if not path and use_collector and os.path.exists(COLLECT):
        out = tempfile.mkdtemp(prefix="guide-candidates-")
        cmd = [sys.executable, "-I", COLLECT, "--out", out, "--scope", "work", "--no-support"]
        if since:
            cmd += ["--since", since]
        print("Building corpus with the capabilities-matrix collector", file=sys.stderr)
        if subprocess.run(cmd, stdout=subprocess.DEVNULL).returncode == 0:
            path = os.path.join(out, "corpus.jsonl")
            notes.append("capabilities-matrix collector (Claude Code + its configured claude.ai caches; see "
                         + os.path.join(out, "collect_report.md") + ")")
        else:
            notes.append("capabilities-matrix collector failed, so the built-in reader was used")
    rows = []
    if path:
        with open(path, encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                if r.get("source") in ("claude-code", "claude.ai") and not (since and (r.get("last") or "") < since):
                    rows.append(r)
        if not notes:
            notes.append("corpus file " + path)
    else:
        rows = read_code_sessions(since)
        notes.append(f"built-in reader: {len(rows)} Claude Code sessions" if rows
                     else "no Claude Code sessions under " + PROJECTS)
        for c in caches:
            if os.path.exists(c):
                got = read_claude_ai_cache(c, since)
                rows += got
                notes.append(f"claude.ai cache {c}: {len(got)} chats")
            else:
                notes.append(f"claude.ai cache not found, skipped: {c}")
        if not caches:
            notes.append("no claude.ai cache given, so claude.ai history was not scanned (optional)")
    return rows, notes


def published():
    """Published repo slugs (local folders) and the ideas doc's row text, for the 'covered' flag."""
    slugs = {}
    if os.path.isdir(GUIDES):
        for d in os.listdir(GUIDES):
            if os.path.isdir(os.path.join(GUIDES, d, ".git")):
                slugs[d] = tokens(d.replace("-", " "))
    # Ideas-doc rows (candidates, skipped and merged ones included): "| 14 | `slug` | ..."
    ideas = {}
    if os.path.exists(IDEAS):
        for line in open(IDEAS, encoding="utf-8"):
            m = re.match(r"\| (\d+) \| [^|]*?`([a-z0-9-]+)`", line)
            if m:
                ideas[f"ideas row {m.group(1)} ({m.group(2)})"] = tokens(m.group(2).replace("-", " "))
    return slugs, ideas


def score(r):
    """Uncapped: long builds should outrank short ones. Returns (score, evidence, code files)."""
    user = " ".join(t["text"] for t in r.get("user_turns", []))
    tail = r.get("claude_last", "")
    files = [f for f in r.get("files_written", []) if CODE_EXT.search(f)]
    cmds = " ".join(r.get("commands", {}).keys())
    build_hits = len(BUILD.findall(user))
    ran = RAN.findall(user + " " + tail)
    tools = sum(r.get("tools", {}).values())  # claude.ai: inline tool calls are the build signal
    s = len(files) * 2 + build_hits + min(tools, 40) // 4
    s += 3 if re.search(r"\b(node|python|curl|git push|gh repo|clasp|npm)\b", cmds) else 0
    s += 5 if ran else 0
    if r.get("n_user_turns", 0) < 3:
        s -= 6
    if len(REPORT_ONLY.findall(user)) > build_hits:
        s -= 5
    evidence = []
    if files:
        evidence.append(f"{len(files)} code files")
    if build_hits:
        evidence.append(f"{build_hits} build asks")
    if tools and r["source"] == "claude.ai":
        evidence.append(f"{tools} tool calls")
    if ran:
        m = RAN.search(user + " " + tail)
        evidence.append("ran: " + m.group(0).lower())
    return s, evidence, files


def group_key(r):
    """One row per piece of work: same source, same title with fork/continuation markers removed."""
    title = re.sub(r"\((fork|continued)[^)]*\)", "", (r.get("title") or "").lower())
    title = re.sub(r"\s+", " ", title).strip()
    if not title or title in ("chat", "untitled"):
        title = (r["user_turns"][0]["text"] if r.get("user_turns") else "")[:60].lower()
    return (r["source"], title)


def covered_by(r, slugs, ideas):
    """A repo covers a conversation when most of the repo's distinctive words appear in the
    conversation's title and first asks. Platform names are ignored: they match everything."""
    t = tokens(r.get("title", "") + " " + " ".join(u["text"] for u in r.get("user_turns", [])[:5]))
    best, label = 0.0, ""
    named = [("repo " + s, st) for s, st in slugs.items()] + list(ideas.items())
    for name, st in named:
        if len(st) < 2:
            continue
        frac = len(t & st) / len(st)
        if len(t & st) >= 2 and frac >= 0.5 and frac > best:
            best, label = frac, name
    return label


def build_material(rs):
    """Project folders the conversations wrote code into that still exist on disk: the ideas
    doc's readiness test. Scratchpad and temp files don't count."""
    found = set()
    for r in rs:
        for f in r.get("files_written", []):
            f = f.replace("\\", "/")
            if "/AppData/" in f or "/scratchpad/" in f or not CODE_EXT.search(f):
                continue
            if not os.path.exists(f):
                continue
            for root in WORK_ROOTS:
                if f.lower().startswith(root.lower() + "/"):
                    top = f[len(root) + 1:].split("/", 1)[0]
                    found.add(os.path.basename(root) + "/" + top + "/")
                    break
    return sorted(found)[:4]


def next_row_number():
    nums = [int(m) for m in re.findall(r"^\| (\d+) \|", open(IDEAS, encoding="utf-8").read(), re.M)] \
        if os.path.exists(IDEAS) else []
    return max(nums, default=0) + 1


def doc_rows(cands, groups_by_title, start):
    """Draft rows in the ideas doc's "Ranked candidates" format. Claude rewrites the slug,
    the generic description and the notes, and files each row in the right section."""
    out = ["| # | Proposed repo slug | What it does (generic) | Platforms | Evidence (source + week/date) | "
           "Build material available | Status | Notes (overlap, sanitize risk) |",
           "|---|---|---|---|---|---|---|---|"]
    n = start
    for c in cands:
        rs = groups_by_title[(c["source"], c["key"])]
        mat = build_material(rs)
        src = "claude.ai chat" if c["source"] == "claude.ai" else "Claude Code session"
        ev = f"{src} \"{c['title']}\" ({c['date']}, {c['sessions']} session(s)): {c['link']}"
        status = ("ran (" + c["evidence"].split("ran: ")[1] + ": confirm)") if "ran: " in c["evidence"] \
            else "no run evidence found: prove it ran"
        out.append(f"| {n} | `TBD` | TBD from the chat: {c['title']} | {c['platforms']} | {ev} | "
                   f"{', '.join('`' + m + '`' for m in mat) or 'chat only'} | {status} | "
                   f"{c['evidence']}; check overlap with published repos and sanitize risk |")
        n += 1
    return out


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", default="", help="existing corpus.jsonl from capabilities-matrix collect.py")
    ap.add_argument("--since", default="", help="only conversations changed on or after YYYY-MM-DD")
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--min-score", type=int, default=6)
    ap.add_argument("--out", default="", help="write the table here (Markdown) as well as printing it")
    ap.add_argument("--claude-ai-cache", action="append", default=[],
                    help="optional claude.ai connector cache.sqlite to include (repeatable)")
    ap.add_argument("--no-collector", action="store_true", help="use the built-in reader even if "
                    "the capabilities-matrix collector is installed")
    ap.add_argument("--guides", default="", help="folder of published guide repos (default ~/github-guides)")
    ap.add_argument("--ideas", default="", help="repo ideas doc (default ~/github-guides/repo-ideas.md)")
    ap.add_argument("--work-root", action="append", default=[], help="a folder you keep project code in; "
                    "code written under it counts as build material (repeatable; default: the guides "
                    "folder's parent)")
    ap.add_argument("--doc-rows", default="", help="also write draft rows in the ideas doc's Ranked "
                    "candidates format (numbered after its highest row) to this file; never edits the doc")
    args = ap.parse_args()

    global GUIDES, IDEAS, WORK_ROOTS
    GUIDES = args.guides or GUIDES
    IDEAS = args.ideas or IDEAS
    WORK_ROOTS = [os.path.abspath(os.path.expanduser(w)).replace(BS, "/").rstrip("/")
                  for w in (args.work_root or [os.path.dirname(os.path.abspath(GUIDES))])]
    rows, notes = load_corpus(args.corpus, args.since, args.claude_ai_cache, not args.no_collector)
    slugs, ideas = published()

    groups = defaultdict(list)
    for r in rows:
        if not r.get("personal"):
            groups[group_key(r)].append(r)

    cands = []
    for key, rs in groups.items():
        scored = sorted((score(r) + (r,) for r in rs), key=lambda x: -x[0])
        s, ev, files, r = scored[0]
        s += min(len(rs) - 1, 5) * 2  # the same work coming back across sessions counts for it
        if s < args.min_score:
            continue
        cands.append({
            "score": s, "source": r["source"], "account": r.get("account", ""),
            "date": max((x.get("last") or "") for x in rs)[:10], "sessions": len(rs),
            "title": (r.get("title") or "")[:70].replace("|", "/"),
            "platforms": ", ".join(list(r.get("platforms") or {})[:3]),
            "evidence": "; ".join(ev), "covered": covered_by(r, slugs, ideas),
            "link": re.sub(r" in [A-Za-z]--Users-[^-]+-", " in ", r.get("link", "")),
            "key": key[1],
        })

    def table(rows_):
        out = ["| Score | Last | Sessions | Title | Platforms | Evidence | Maybe covered by | Link |",
               "|---|---|---|---|---|---|---|---|"]
        for c in rows_:
            out.append(f"| {c['score']} | {c['date']} | {c['sessions']} | {c['title']} | {c['platforms']} | "
                       f"{c['evidence']} | {c['covered']} | {c['link']} |")
        return out

    lines = ["# Guide candidates", "",
             f"{len(rows)} conversations read; {len(groups)} pieces of work after merging continued "
             f"sessions and forks; {len(cands)} scored {args.min_score}+. Shortlist only: prove each "
             f"ran and who built it before building.", "",
             "Sources read: " + "; ".join(notes) + ".", ""]
    for src, name in (("claude-code", "Claude Code sessions"), ("claude.ai", "claude.ai chats")):
        part = sorted((c for c in cands if c["source"] == src), key=lambda c: (-c["score"], c["date"]))
        new = [c for c in part if not c["covered"]][:args.top]
        old = [c for c in part if c["covered"]]
        lines += [f"## {name}: not yet published ({len(new)} shown)", ""] + table(new) + [""]
        lines += [f"<details><summary>{name}: probably already covered ({len(old)})</summary>", ""]
        lines += table(old[:args.top]) + ["", "</details>", ""]
    text = "\n".join(lines) + "\n"
    print(text)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text)
    if args.doc_rows:
        new = sorted((c for c in cands if not c["covered"]), key=lambda c: (-c["score"], c["date"]))
        # Interleave the two sources so claude.ai work isn't pushed off the end by long Code sessions.
        code = [c for c in new if c["source"] == "claude-code"][:args.top]
        chat = [c for c in new if c["source"] == "claude.ai"][:args.top]
        mixed = [c for pair in zip(code, chat) for c in pair] + code[len(chat):] + chat[len(code):]
        rows_md = doc_rows(mixed, groups, next_row_number())
        with open(args.doc_rows, "w", encoding="utf-8") as f:
            f.write("<!-- Draft rows for Repo_Ideas_2026-09-29_v1.0.md, Ranked candidates. Not the doc itself. -->\n\n")
            f.write("\n".join(rows_md) + "\n")
        print(f"Draft doc rows ({len(rows_md) - 2}): {args.doc_rows}", file=sys.stderr)


if __name__ == "__main__":
    main()
