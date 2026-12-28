# Resume Work

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-6f42c1)](https://agentskills.io/)
[![Release](https://img.shields.io/github/v/release/KageRyo/resume-work.skill)](https://github.com/KageRyo/resume-work.skill/releases)
[![License: MIT](https://img.shields.io/github/license/KageRyo/resume-work.skill)](LICENSE)

English | [正體中文](README.zh-TW.md)

Resume Work picks up what an earlier Claude Code or Codex session left unfinished. It finds the session, checks its claims against Git and your files, and continues from the first step that is not done.

## What it does

| Part | What the agent does |
| --- | --- |
| Find | Lists recent Claude Code and Codex sessions for a folder, with the command to reopen each one. |
| Check | Looks for the commit, PR, file or test behind each thing the old session said it did. |
| Protect | Keeps uncommitted changes, and stays out of a checkout that another session is using. |
| Continue | Starts at the first unfinished step and keeps to the limits of the original request. |
| Hand off | Writes a short note for the next session when work has to stop halfway. |

Your own instructions and the rules in your repository come first. The skill fills in what they do not cover.

## Use it

```text
$resume-work Codex stopped halfway in this repository. Take over.
```

```text
/resume-work Where did we leave off yesterday? Only tell me, do not change anything.
```

```text
/resume-work Write a handoff. I will continue on another computer.
```

Use `$resume-work` in Codex and `/resume-work` in Claude Code, Cursor and Copilot. The skill also loads on its own when a request matches.

## What you need

The search script needs Python 3.9 or later and nothing else. It reads the history files that Claude Code and Codex keep on your computer and sends nothing over the network. When a prompt mentions a password, token or key, the rest of that prompt is hidden. A password with no such word next to it may still show, so do not post the output in public.

## Install

Install the whole folder as `resume-work`, with every file in it. The folder name must match the `name` in `SKILL.md`.

### Ask your agent to install it

Open your project and paste the prompt below into a coding agent with access to your project files.

```text
Install resume-work from https://github.com/KageRyo/resume-work.skill for my current project.
Read the README and install the skill in this project using the method your agent supports.
Install the full skill folder as resume-work, including SKILL.md and scripts/.
Keep any existing installation and tell me if the destination is already in use.
Verify the installed files and, if available, check the agent's skill list.
Report the installed path and how to invoke it. If you can't install it here, give me the manual steps.
```

### With the skills CLI

[`skills`](https://github.com/vercel-labs/skills) installs Agent Skills for many agents at once. It needs Node.js 22.20 or later.

```sh
npx skills add KageRyo/resume-work.skill
```

Pick the agents when it asks, or name them with `-a`, for example `-a claude-code -a codex`. Add `-g` to install for your user instead of the current project.

### With git

Clone once into the shared `~/.agents/skills` folder. Codex reads it directly, and Cursor and OpenCode also read it. Link the same folder for agents that only read their own folder:

```sh
git clone https://github.com/KageRyo/resume-work.skill.git ~/.agents/skills/resume-work

# Claude Code
mkdir -p ~/.claude/skills
ln -sn ~/.agents/skills/resume-work ~/.claude/skills/resume-work
```

`ln -sn` stops if `~/.claude/skills/resume-work` already exists. In that case, check where it points before you replace it. On Windows, copy the folder instead of linking it. To update, run `git -C ~/.agents/skills/resume-work pull`. To stay on a release, run `git -C ~/.agents/skills/resume-work checkout v0.1.3`.

Where each agent looks, and how to call the skill:

| Agent | For your user | For one project | Call it with |
| --- | --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/resume-work` | `.claude/skills/resume-work` | `/resume-work` |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/resume-work` | `.agents/skills/resume-work` | `$resume-work`, or choose it from `/skills` |
| [Google Antigravity CLI (`agy`)](https://antigravity.google/docs/skills/#cli-skill-locations) | `~/.gemini/config/skills/resume-work` | `.agents/skills/resume-work` | `/resume-work` |
| [Cursor](https://cursor.com/docs/skills) | `~/.cursor/skills/resume-work` or `~/.agents/skills/resume-work` | `.cursor/skills/resume-work` or `.agents/skills/resume-work` | `/resume-work` |
| [GitHub Copilot in VS Code](https://code.visualstudio.com/docs/copilot/customization/agent-skills) | `~/.copilot/skills/resume-work` | `.github/skills/resume-work` | `/resume-work` |
| [OpenCode](https://opencode.ai/docs/skills/) | `~/.config/opencode/skills/resume-work` or `~/.agents/skills/resume-work` | `.opencode/skills/resume-work` or `.agents/skills/resume-work` | Name the skill in your prompt |

Each agent also loads the skill on its own when a request matches the description in `SKILL.md`. If the skill doesn't show up after installation, use the links in the table to check where your agent loads skills.

#### Google Antigravity CLI (`agy`)

Run this from the project root.

```sh
git clone https://github.com/KageRyo/resume-work.skill.git .agents/skills/resume-work
```

For all projects, clone to `~/.gemini/config/skills/resume-work`. In an open `agy` session, run `/skills reload`, then use `/resume-work`.

### Claude.ai

Download `resume-work.zip` from the [latest release](https://github.com/KageRyo/resume-work.skill/releases/latest) and upload it under **Customize > Skills**. Code execution must be turned on. The ZIP holds one `resume-work/` folder, which is the layout Claude.ai expects.

### Other agents

If your agent only supports project rules or a system prompt, add the text of `SKILL.md` there.

## Files

| Path | Contents |
| --- | --- |
| [SKILL.md](SKILL.md) | The instructions the agent reads. |
| [scripts/find_sessions.py](scripts/find_sessions.py) | Lists recent Claude Code and Codex sessions on this computer. |
| [agents/openai.yaml](agents/openai.yaml) | Display name and default prompt for Codex. |

## License

Released under the [MIT License](LICENSE). Copyright © 2026 Chien-Hsun Chang.
