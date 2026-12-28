# Resume Work

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-6f42c1)](https://agentskills.io/)
[![Release](https://img.shields.io/github/v/release/KageRyo/resume-work.skill)](https://github.com/KageRyo/resume-work.skill/releases)
[![License: MIT](https://img.shields.io/github/license/KageRyo/resume-work.skill)](LICENSE)

[English](README.md) | 正體中文

Resume Work 接手 Claude Code 或 Codex 之前做到一半的工作。它會找出那次對話，拿 Git 和檔案核對實際做到哪裡，再從還沒完成的第一步繼續。

## 它會做什麼

| 項目 | agent 會做的事 |
| --- | --- |
| 尋找 | 列出某個資料夾最近的 Claude Code 和 Codex 對話，附上重新開啟的指令。 |
| 核對 | 之前說做完的每一件事，都去找對應的 commit、PR、檔案或測試結果。 |
| 保護 | 保留還沒 commit 的修改，也不會動到另一個對話正在用的工作目錄。 |
| 繼續 | 從還沒完成的第一步開始，範圍照你原本的要求。 |
| 交接 | 工作必須停在一半時，替下一次對話留一份簡短的交接說明。 |

你自己的指示和 repo 裡的規則優先，它們沒寫到的部分才照這個 skill。

## 怎麼用

```text
$resume-work Codex 在這個 repo 做到一半停了，你接手。
```

```text
/resume-work 昨天做到哪裡？先告訴我就好，不要改東西。
```

```text
/resume-work 寫一份交接，我等等要換電腦繼續。
```

Codex 用 `$resume-work`，Claude Code、Cursor 和 Copilot 用 `/resume-work`。需求符合時，agent 也會自己載入。

## 需要準備什麼

搜尋腳本只需要 Python 3.9 以上。它讀的是 Claude Code 和 Codex 存在你電腦上的對話紀錄，不會連網。訊息裡只要提到密碼、token、金鑰、帳號或 `ssh` 登入，就整則不顯示。旁邊沒有這些字的密碼還是可能露出來，所以輸出內容不要公開貼出去。

## 安裝

把整個資料夾裝成 `resume-work`，保留裡面所有檔案。資料夾名稱要跟 `SKILL.md` 裡的 `name` 一致。

### 貼 prompt 給 agent 安裝

打開專案，再把下面的 prompt 貼給能存取專案檔案的 agent。

```text
請從 https://github.com/KageRyo/resume-work.skill 把 resume-work 安裝到我目前的專案。
先看 README，再用你支援的方式把 skill 安裝到目前的專案。
把整個 skill 資料夾裝進去，包含 SKILL.md 和 scripts/。
如果目的地已經有檔案或連結，請保留原本的安裝並告訴我。
裝完檢查檔案是否齊全，如果 agent 有 skill 清單，也確認清單裡找得到它。
請回報安裝路徑和叫用方式。如果這裡無法直接安裝，請給我手動步驟。
```

### 用 skills CLI 安裝

[`skills`](https://github.com/vercel-labs/skills) 可以一次幫多種 agent 安裝 Agent Skills，需要 Node.js 22.20 以上。

```sh
npx skills add KageRyo/resume-work.skill
```

它問要裝給哪些 agent 時勾選即可，也可以用 `-a` 直接指定，例如 `-a claude-code -a codex`。加 `-g` 會裝在使用者層級，所有專案都能用。

### 用 git 安裝

先 clone 一份到共用的 `~/.agents/skills`。Codex 會直接讀這裡，Cursor 和 OpenCode 也會讀。只讀自己資料夾的 agent，再用連結指到同一份：

```sh
git clone https://github.com/KageRyo/resume-work.skill.git ~/.agents/skills/resume-work

# Claude Code
mkdir -p ~/.claude/skills
ln -sn ~/.agents/skills/resume-work ~/.claude/skills/resume-work
```

如果 `~/.claude/skills/resume-work` 已經存在，`ln -sn` 會停下來不動。這時先看它指到哪裡，再決定要不要換掉。Windows 上改用複製，不用連結。要更新就執行 `git -C ~/.agents/skills/resume-work pull`；想固定在某個版本，執行 `git -C ~/.agents/skills/resume-work checkout v0.1.5`。

各 agent 讀哪個資料夾、怎麼叫用：

| Agent | 使用者層級 | 單一專案 | 叫用方式 |
| --- | --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/resume-work` | `.claude/skills/resume-work` | `/resume-work` |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/resume-work` | `.agents/skills/resume-work` | `$resume-work`，或從 `/skills` 選 |
| [Google Antigravity CLI（`agy`）](https://antigravity.google/docs/skills/#cli-skill-locations) | `~/.gemini/config/skills/resume-work` | `.agents/skills/resume-work` | `/resume-work` |
| [Cursor](https://cursor.com/docs/skills) | `~/.cursor/skills/resume-work` 或 `~/.agents/skills/resume-work` | `.cursor/skills/resume-work` 或 `.agents/skills/resume-work` | `/resume-work` |
| [VS Code 的 GitHub Copilot](https://code.visualstudio.com/docs/copilot/customization/agent-skills) | `~/.copilot/skills/resume-work` | `.github/skills/resume-work` | `/resume-work` |
| [OpenCode](https://opencode.ai/docs/skills/) | `~/.config/opencode/skills/resume-work` 或 `~/.agents/skills/resume-work` | `.opencode/skills/resume-work` 或 `.agents/skills/resume-work` | 在提示裡直接寫 skill 名稱 |

需求符合 `SKILL.md` 的描述時，agent 也會自己載入這個 skill。安裝後如果找不到 skill，請用上表的連結確認你的 agent 讀哪個資料夾。

#### Google Antigravity CLI（`agy`）

請在專案根目錄執行下面的指令。

```sh
git clone https://github.com/KageRyo/resume-work.skill.git .agents/skills/resume-work
```

如果每個專案都要用，改 clone 到 `~/.gemini/config/skills/resume-work`。已經開著 `agy` 的話，先執行 `/skills reload`，再用 `/resume-work` 叫用。

### Claude.ai

到[最新版本](https://github.com/KageRyo/resume-work.skill/releases/latest)下載 `resume-work.zip`，在 **Customize > Skills** 上傳。需要先開啟程式碼執行功能。ZIP 裡只有一個 `resume-work/` 資料夾，符合 Claude.ai 要求的結構。

### 其他 agent

如果 agent 只支援專案規則或系統提示，把 `SKILL.md` 的內容放進去。

## 檔案

| 路徑 | 內容 |
| --- | --- |
| [SKILL.md](SKILL.md) | agent 讀的指示。 |
| [scripts/find_sessions.py](scripts/find_sessions.py) | 列出這台電腦上最近的 Claude Code 和 Codex 對話。 |
| [agents/openai.yaml](agents/openai.yaml) | Codex 的顯示名稱和預設提示。 |

## 授權

採用 [MIT License](LICENSE)。Copyright © 2026 Chien-Hsun Chang.
