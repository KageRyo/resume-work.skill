---
name: resume-work
description: Pick up work that an earlier session or another coding agent left unfinished, or write a handoff for the next one. Finds recent Claude Code and Codex sessions, compares what they claimed with Git and the files, then continues from the first unfinished step. Use for "continue where we left off", "take over from Codex", "接手", "繼續上次的" or after a crash.
license: MIT
---

# Resume Work

Find what was really finished, then continue. A session's last message is a claim. The files and Git show what happened.

## 1. Find the session

If the user names a file, branch, PR or session, start there. Otherwise list recent sessions on this computer:

```sh
python3 <skill-folder>/scripts/find_sessions.py --cwd . --days 7
```

It reads local Claude Code and Codex history, sends nothing anywhere, and prints the time, tool, folder, session ID and the last few prompts. Prompts that mention passwords, tokens or logins are not shown. Still treat the output as private.

Pick the session that matches the user's hint, folder and time. If two fit equally well, ask which one, and show both in one line each.

Open the full transcript only when the prompts and the files do not explain the task. Read the end first.

## 2. Check that nobody is still working on it

Look for running agent processes, files changed in the last few minutes, and Git lock files. If another session is active in the same checkout, do not edit there. Use a separate worktree, or tell the user.

## 3. Compare the claims with the facts

```sh
git status --short --branch
git log --oneline -10
git worktree list
git stash list
gh pr list --author @me --state open
```

- Uncommitted changes may be the only copy of the work. Never discard, stash or reset them to get a clean start.
- For each thing the session said it did, find it: the commit, the PR state, the output file, the passing test. Run the test again if the code changed since.
- Check whether background jobs finished, and whether they succeeded.
- Ignored files, such as results and models, do not show in `git status`. Look for them by path.

## 4. Say where things stand

Before continuing, write a few lines:

- **Done:** checked against files, commits or PRs.
- **Left:** in order, starting with the next step.
- **Unclear:** claimed, but no evidence found.

## 5. Continue

If the user asked to continue or take over, start with the first unfinished step now. Do not redo finished work, and do not start the task again from zero.

Keep to the original request and its limits: which files, which repository, what not to touch. An approval in the old session to merge, release, delete or send counts only for that exact item, and only if it has not been used. Anything new needs a new approval.

If the user only asked what the status is, stop after step 4.

## Write a handoff

When work must stop halfway, or the user asks for a handoff, leave a note where the next session will look. Use the project's own status file if there is one. Otherwise write a local file that Git ignores.

```markdown
# Handoff: <task> (<date and time>)

Goal: <what the user asked for, and its limits>
Where: <repository, branch, worktree, PR>
Done: <with commit, file or PR>
Next: <the first step, with its command>
Running: <background jobs, and how to check them>
Waiting for the user: <decisions or approvals>
Do not touch: <files or branches used by others>
```

Write only what the next session cannot see from Git. Leave out passwords and tokens. Replace the old note instead of adding another one, and delete it when the work is finished.
