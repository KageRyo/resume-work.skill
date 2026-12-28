#!/usr/bin/env python3
"""List recent Claude Code and Codex sessions stored on this computer.

Reads local history files only and sends nothing over the network. Standard
library only.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

# A keyword, an optional English suffix such as "_PROD" or "s", then an optional separator.
KEYWORD = (
    r"(?:(?:pass(?:word|wd|phrase)?|pwd|secret|token|credential|(?:api|access|private|secret)[_-]?key)"
    r"(?:s\b|[_-][A-Za-z0-9_-]+(?=[\"']?\s*[:：=]))?|密碼|金鑰)"
    r"[\"']?\s*(?:is\b|是|為|[:：=]+)?\s*"
)
MASKS = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)", re.S), "***"),
    (re.compile(r"(://[^/\s:@]*:)[^@\s/]+@"), r"\1***@"),
    # Everything after an Authorization header up to the closing quote, whatever the scheme is.
    (re.compile(r"(?i)(authorization[\"']?\s*[:=]\s*[\"']?)[^\"'\r\n]+"), r"\1***"),
    (re.compile(r"(?i)\b(bearer|basic)\s+[\w.~+/=-]{8,}"), r"\1 ***"),
    # A quoted value may hold spaces; an unquoted one ends at a space or punctuation
    # and starts with an ASCII character, so that Chinese text about passwords stays readable.
    (re.compile(rf"(?i)({KEYWORD})([\"'])(?:(?!\2).)+(?:\2|$)"), r"\1\2***\2"),
    (re.compile(rf"(?i)({KEYWORD})(?!\*\*\*|(?:bearer|basic) \*\*\*)(?=[!-~])[^\s\"',，;；)）]{{4,}}"), r"\1***"),
    (re.compile(r"\b(?:gh[pousr]_|github_pat_|glpat-|npm_|pypi-|hf_|sk-|xox[abpr]-|AKIA|AIza)[\w-]{8,}"), "***"),
    (re.compile(r"\beyJ[\w-]+\.[\w-]+\.[\w-]+"), "***"),
]


def mask(text):
    for pattern, new in MASKS:
        text = pattern.sub(new, text)
    return text


def read_jsonl(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if isinstance(row, dict):
                    yield row
    except OSError:
        return


def add(sessions, key, when, cwd, text):
    s = sessions.setdefault(key, {"last": 0, "cwd": "", "prompts": []})
    s["last"] = max(s["last"], when)
    s["cwd"] = cwd or s["cwd"]
    if text.strip():
        s["prompts"].append((when, " ".join(text.split())))


def claude(home, sessions):
    for r in read_jsonl(home / "history.jsonl"):
        if r.get("sessionId") and r.get("timestamp"):
            add(sessions, ("claude", r["sessionId"]), r["timestamp"] / 1000, r.get("project", ""), r.get("display") or "")


def codex(home, sessions, since):
    found = {}
    for r in read_jsonl(home / "history.jsonl"):
        if r.get("session_id") and r.get("ts", 0) >= since:
            add(found, ("codex", r["session_id"]), r["ts"], "", r.get("text") or "")
    if found:
        # The working folder is only in the first line of each session file.
        wanted = {key[1]: s for key, s in found.items()}
        for folder in ("sessions", "archived_sessions"):
            for path in (home / folder).rglob("*.jsonl"):
                sid = path.stem[-36:]
                if sid in wanted and not wanted[sid]["cwd"]:
                    first = next(read_jsonl(path), {})
                    wanted[sid]["cwd"] = (first.get("payload") or {}).get("cwd", "")
    sessions.update(found)


def related(folder, cwd):
    if not folder:
        return True  # unknown folder: show it instead of hiding it
    a, b = os.path.realpath(folder), os.path.realpath(cwd)
    return a == b or a.startswith(b + os.sep) or b.startswith(a + os.sep)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--days", type=float, default=7)
    ap.add_argument("--cwd", help="only sessions in this folder, its parents or its subfolders")
    ap.add_argument("--grep", help="only sessions with a prompt that matches this regular expression")
    ap.add_argument("--limit", type=int, default=10, help="how many sessions to show")
    ap.add_argument("--prompts", type=int, default=3, help="how many recent prompts to show per session")
    ap.add_argument("--width", type=int, default=160, help="how many characters to show per prompt")
    a = ap.parse_args()

    since = dt.datetime.now().timestamp() - a.days * 86400
    sessions = {}
    claude(Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"), sessions)
    codex(Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex"), sessions, since)

    rows = [(s["last"], key, s) for key, s in sessions.items() if s["last"] >= since]
    if a.cwd:
        rows = [r for r in rows if related(r[2]["cwd"], a.cwd)]
    if a.grep:
        try:
            pattern = re.compile(a.grep, re.I)
        except re.error as e:
            sys.exit(f"error: bad --grep pattern: {e}")
        rows = [r for r in rows if any(pattern.search(t) for _, t in r[2]["prompts"])]
    rows.sort(key=lambda r: r[0], reverse=True)

    if not rows:
        print("No matching sessions.")
    resume = {"claude": "claude --resume", "codex": "codex resume"}
    for last, (tool, sid), s in rows[: a.limit]:
        print(f"{dt.datetime.fromtimestamp(last):%Y-%m-%d %H:%M}  {tool:6}  {s['cwd'] or '(folder unknown)'}")
        print(f"  {resume[tool]} {sid}")
        for _, text in sorted(s["prompts"])[-a.prompts:]:
            text = mask(text)
            print(f"  > {text[:a.width]}{'…' if len(text) > a.width else ''}")
    if len(rows) > a.limit:
        print(f"({len(rows) - a.limit} more; use --limit)")


if __name__ == "__main__":
    main()
