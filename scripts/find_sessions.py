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

# Secrets that can be recognized by their own shape.
SHAPES = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)", re.S), "***"),
    (re.compile(r"(://[^/\s:@]*:)[^@\s/]+@"), r"\1***@"),
    (re.compile(r"(?i)\b(bearer|basic|digest)\s+\S.*", re.S), r"\1 ***"),
    (re.compile(r"\b(?:gh[pousr]_|github_pat_|glpat-|npm_|pypi-|hf_|sk-|xox[abpr]-|AKIA|AIza|eyJ)[\w.-]{8,}"), "***"),
    # Letters, digits and a symbol together look like a password.
    (re.compile(r"(?<!\S)(?=[^\s/]*[A-Za-z])(?=[^\s/]*\d)(?=[^\s/]*[!@#$%^&*])[^\s/]{8,}"), "***"),
]
KEYWORD = re.compile(
    r"pass(?:word|wd|phrase|code)|\bpass\s*[:=]|pwd|secret|token|credential|authorization"
    r"|(?:api|access|private|ssh|encryption)[\s_-]?key|密[碼码]|金鑰|密钥|口令|憑證|凭证|權杖|驗證碼|验证码"
    # People often paste a password right after a login name or an ssh command.
    r"|帳號|账号|username|\bssh\s.{0,80}?(?:\*\*\*|\S+@\S+)",
    re.I,
)


def mask(text):
    """Hide secrets. When in doubt, hide more: the output only has to identify a session."""
    for pattern, new in SHAPES:
        text = pattern.sub(new, text)
    hit = KEYWORD.search(text)
    if not hit:
        return text
    # Guessing where a value starts and ends goes wrong, so drop everything after the keyword.
    before, after = text[: hit.start()], text[hit.end():]
    before = re.sub(r"(?=[!-~]*[A-Za-z])(?=[!-~]*\d)[!-~]{4,}", "***", before)
    before = re.sub(r"[!-~]{4,}(?=\s*(?:是|為|is)\s*(?:the |my |our )?$)", "***", before)  # "<value> 是密碼"
    if re.search(r"[!-~]{4,}", after.replace("***", "")):
        after = " *** (rest hidden)"
    return before + hit.group(0) + after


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
