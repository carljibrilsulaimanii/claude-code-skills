"""
build_share.py -- share-skill
Author:  Jibril Sulaiman (with Claude Code)
Created: 2026-11-25
Lives:   <skills folder>/share-skill/scripts/build_share.py
Deploy:  Run locally. It never publishes anything; Claude publishes the folder it writes
         with the Artifact tool. Never point --out at the skill folder itself.

What it does
  Packages a Claude Code skill folder into a share-page folder:
    <out>/index.html          the page (from assets/page-template.html)
    <out>/skill/...           the skill's files; types the artifact host won't serve as
                              text get ".txt" added (server.py -> server.py.txt)
    <out>/skill/manifest.json where each published file installs on the teammate's PC
  Scans the copy for keys and tokens (blocks, exit 2) and for personal details
  (warns). Prints the `files` map to pass to the Artifact tool.
  With --verify, byte-compares files fetched back from the artifact with <out>/skill.

Why it exists
  Hand-built share pages drifted: one linked a personal GitHub instead of carrying the
  files. This makes every page the same and refuses to package a live secret.

Usage
  python build_share.py --skill DIR --out DIR --title "Page Name"
         [--summary TEXT] [--prompt-tail TEXT] [--content FILE] [--url ARTIFACT_URL]
         [--version 1.0.0] [--author NAME] [--exclude GLOB ...] [--allow NAME ...]
         [--no-copy]
  python build_share.py --verify FETCHED_DIR --out DIR

Exit codes: 0 ok, 1 usage or verify failure, 2 secret found.
"""
import argparse
import datetime
import fnmatch
import html
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL_ROOT = HERE.parent
TEMPLATE = SKILL_ROOT / "assets" / "page-template.html"
PERSONAL = SKILL_ROOT / "personal-patterns.txt"

# Served as-is by the artifact host. Everything else gets ".txt" appended.
KEEP_EXT = {".md", ".txt", ".json", ".csv", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf"}
SKIP_DIRS = {".venv", "venv", "__pycache__", "node_modules", ".git", ".pytest_cache"}
SKIP_GLOBS = ["*cookies*.txt", "*.sqlite", "*.sqlite-*", "*.db", "*.log", "*.pyc", ".DS_Store",
              "Thumbs.db", "*.bak", "*.bak-*", "*.tmp", "*.zip"]
TEXT_LIMIT = 2_000_000  # bytes; bigger files are skipped by the scanner with a warning

SECRETS = {
    "anthropic_key": r"sk-ant-[A-Za-z0-9_-]{20,}",
    "stripe_key": r"\b(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{10,}",
    "hubspot_pat": r"\bpat-(?:na|eu|ap)\d-[0-9a-f-]{20,}",
    "slack_token": r"\bxox[abposr]-[A-Za-z0-9-]{10,}",
    "github_token": r"\b(?:ghp|gho|ghs|ghu)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}",
    "aws_key": r"\bAKIA[0-9A-Z]{16}\b",
    "google_api_key": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "meta_token": r"\bEAA[A-Za-z0-9]{40,}",
    "openai_key": r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}",
    "private_key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "jwt": r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}",
    "bearer_value": r"Bearer\s+[A-Za-z0-9._~+/=-]{24,}",
    "assigned_secret": r"(?i)\b(?:password|passwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token)\b\s*[:=]\s*[\"']?(?!PASTE|REPLACE|YOUR|<|\$|%|\{)[A-Za-z0-9/+_.-]{16,}",
}
WARNINGS = {
    "user_folder": r"(?i)C:[\\/]+Users[\\/]+(?!you\b|<|%|\{|USERNAME\b|Public\b|Default\b)[A-Za-z0-9._-]+",
    "mac_home": r"/Users/(?!you\b|<|\$)[A-Za-z0-9._-]+/",
    "personal_email": r"(?i)\b[A-Za-z0-9._%+-]+@(?:gmail|yahoo|outlook|hotmail|icloud|aol|proton(?:mail)?)\.(?:com|me)\b",
}


def load_personal():
    pats = {}
    if PERSONAL.exists():
        for line in PERSONAL.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                pats[f"personal[{line}]"] = "(?i)" + line
    return pats


def published_name(rel: Path) -> Path:
    return rel if rel.suffix.lower() in KEEP_EXT else rel.with_name(rel.name + ".txt")


def install_name(pub: Path) -> Path:
    """Reverse of published_name: drop a .txt we added (server.py.txt -> server.py)."""
    if pub.suffix.lower() == ".txt":
        inner = Path(pub.stem)
        if inner.suffix and inner.suffix.lower() not in KEEP_EXT:
            return pub.with_name(pub.stem)
    return pub


def skipped(rel: Path, extra):
    if any(part in SKIP_DIRS for part in rel.parts):
        return True
    name = rel.name
    if name == ".env" or (name.startswith(".env.") and not name.endswith(".example")):
        return True
    return any(fnmatch.fnmatch(name, g) or fnmatch.fnmatch(rel.as_posix(), g) for g in SKIP_GLOBS + extra)


def copy_skill(src: Path, dst: Path, extra):
    if dst.exists():
        shutil.rmtree(dst)
    copied, left_out = [], []
    for f in sorted(src.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(src)
        if skipped(rel, extra):
            left_out.append(rel.as_posix())
            continue
        out = dst / published_name(rel)
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, out)
        copied.append(rel.as_posix())
    return copied, left_out


def mask(s):
    return s[:6] + "..." if len(s) > 6 else s


def scan(skill_dir: Path, allow):
    blocks, warns = [], []
    warn_pats = {**WARNINGS, **load_personal()}
    for f in sorted(skill_dir.rglob("*")):
        if not f.is_file() or f.name == "manifest.json":
            continue
        rel = f.relative_to(skill_dir).as_posix()
        if f.stat().st_size > TEXT_LIMIT:
            warns.append(f"{rel}: over {TEXT_LIMIT} bytes, not scanned")
            continue
        text = f.read_bytes().decode("utf-8", errors="ignore")
        for n, line in enumerate(text.splitlines(), 1):
            for name, pat in SECRETS.items():
                if name in allow:
                    continue
                for m in re.finditer(pat, line):
                    blocks.append(f"{rel}:{n}  {name}  {mask(m.group(0))}")
            for name, pat in warn_pats.items():
                for m in re.finditer(pat, line):
                    warns.append(f"{rel}:{n}  {name}  {m.group(0)[:60]}")
    return blocks, warns


def skill_name(skill_dir: Path, out_skill: Path):
    md = out_skill / "SKILL.md"
    if md.exists():
        m = re.search(r"^name:\s*([A-Za-z0-9_-]+)\s*$", md.read_text(encoding="utf-8"), re.M)
        if m:
            return m.group(1)
    return skill_dir.name


def build(a):
    out = Path(a.out).resolve()
    src = Path(a.skill).resolve() if a.skill else None
    out_skill = out / "skill"
    if src and (out == src or src in out.parents or out in src.parents):
        sys.exit("--out must be outside the skill folder (and not contain it).")
    out.mkdir(parents=True, exist_ok=True)

    if a.no_copy:
        if not out_skill.exists():
            sys.exit(f"--no-copy: {out_skill} doesn't exist yet. Build once without it.")
        copied, left_out = None, []
    else:
        if not src or not (src / "SKILL.md").exists():
            sys.exit(f"--skill must be a folder with a SKILL.md: {src}")
        copied, left_out = copy_skill(src, out_skill, a.exclude)

    name = skill_name(src or out, out_skill)
    blocks, warns = scan(out_skill, set(a.allow))

    files = []
    for f in sorted(out_skill.rglob("*")):
        if f.is_file() and f.name != "manifest.json":
            pub = f.relative_to(out_skill)
            files.append({"published": "skill/" + pub.as_posix(),
                          "install_as": install_name(pub).as_posix()})
    today = datetime.date.today().isoformat()
    manifest = {
        "_about": f"{a.title} - install manifest for the {name} skill. Built {today} with "
                  "share-skill. Lists each published file and where it installs. "
                  "Contains no keys.",
        "skill": name,
        "version": a.version,
        "install_to_windows": f"%USERPROFILE%\\.claude\\skills\\{name}",
        "install_to_mac": f"~/.claude/skills/{name}",
        "files": files,
    }
    (out_skill / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    url = a.url or "THIS_PAGE_LINK"
    tail = (a.prompt_tail or "and tell me what it does and how to start using it").strip().rstrip(".")
    prompt = (f"Install the {name} skill from {url}. Read skill/manifest.json from that page "
              f"first, fetch every file it lists, and save each one under "
              f"%USERPROFILE%\\.claude\\skills\\{name}\\ (on a Mac, ~/.claude/skills/{name}/) "
              f"with its install_as name. Show me each path. Then read the installed "
              f"SKILL.md {tail}.")
    content = Path(a.content).read_text(encoding="utf-8") if a.content else ""
    file_list = "\n".join(["skill/manifest.json"] + [f["published"] for f in files])
    zip_files = [[f["published"], f["install_as"]] for f in files]
    footer = f"Built by {html.escape(a.author)}." if a.author else ""
    page = TEMPLATE.read_text(encoding="utf-8")
    repl = {
        "{{TITLE}}": html.escape(a.title),
        "{{SKILL}}": html.escape(name),
        "{{SUMMARY}}": html.escape(a.summary or ""),
        "{{PROMPT}}": html.escape(prompt),
        "{{CONTENT}}": content,
        "{{VERSION}}": html.escape(a.version),
        "{{FILE_LIST}}": html.escape(file_list),
        "{{FOOTER}}": footer,
        "{{AUTHOR}}": html.escape(a.author or "unknown"),
        "{{DATE}}": today,
        "{{OUT}}": html.escape(str(out)),
        "{{SKILL_JSON}}": json.dumps(name).replace("<", "\\u003c"),
        "{{FILES_JSON}}": json.dumps(zip_files).replace("<", "\\u003c"),
    }
    for k, v in repl.items():
        page = page.replace(k, v)
    (out / "index.html").write_text(page, encoding="utf-8", newline="\n")

    files_map = {"skill/manifest.json": "skill/manifest.json"}
    files_map.update({f["published"]: f["published"] for f in files})

    print(f"skill: {name}  version: {a.version}  out: {out}")
    if copied is not None:
        print(f"copied {len(copied)} file(s); left out {len(left_out)}: {left_out[:12]}")
    print(f"published files: {len(files_map)}")
    if not a.url:
        print("NOTE: no --url yet. Publish once, then rebuild with --url <artifact url> --no-copy and republish.")
    for w in warns:
        print("WARN ", w)
    for b in blocks:
        print("BLOCK", b)
    print("FILES_MAP " + json.dumps(files_map))
    if blocks:
        print(f"\n{len(blocks)} possible secret(s). Remove them from {out_skill} (then rebuild with "
              "--no-copy) or rerun with --allow <name> if they are placeholders. Do not publish.")
        sys.exit(2)


def verify(a):
    out_skill = Path(a.out).resolve() / "skill"
    fetched = Path(a.verify).resolve()
    bad = 0
    for f in sorted(out_skill.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(out_skill)
        g = fetched / "skill" / rel
        if not g.exists():
            g = fetched / rel
        if not g.exists():
            print("MISSING", rel.as_posix()); bad += 1
        elif g.read_bytes() != f.read_bytes():
            print("DIFF   ", rel.as_posix()); bad += 1
        else:
            print("same   ", rel.as_posix())
    sys.exit(1 if bad else 0)


def main():
    p = argparse.ArgumentParser(description="Package a Claude Code skill into a share page folder.")
    p.add_argument("--skill")
    p.add_argument("--out", required=True)
    p.add_argument("--title")
    p.add_argument("--summary")
    p.add_argument("--prompt-tail")
    p.add_argument("--content")
    p.add_argument("--url")
    p.add_argument("--version", default="1.0.0")
    p.add_argument("--author", default="")
    p.add_argument("--exclude", action="append", default=[])
    p.add_argument("--allow", action="append", default=[])
    p.add_argument("--no-copy", action="store_true")
    p.add_argument("--verify")
    a = p.parse_args()
    if a.verify:
        return verify(a)
    if not a.title:
        p.error("--title is required when building")
    build(a)


if __name__ == "__main__":
    main()
