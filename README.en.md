# Coach Your Way

[简体中文](README.md)

Configure a health and fitness coach in the AI agent you already use. Start with one habit, track a training goal, or connect several priorities. Pick your own measures of progress and change goals over time while keeping your observations.

## Install and try

Download the skill ZIP and keep `SKILL.md`, `references/`, and `scripts/` together. [Download the skill ZIP](https://github.com/Ronalci/coach-your-way/releases/latest)

| Client | Installation |
|---|---|
| Codex | Copy `coach-your-way/` into the project's `.agents/skills/` or the user skill directory. |
| Claude Code | Copy it into the project's `.claude/skills/` or `~/.claude/skills/`. |
| Kimi Work | Upload the ZIP through its custom skills interface. |
| TRAE, Grok, Doubao Work, and WorkBuddy | Try importing it through the custom skills interface. For file or chat-only environments, share `SKILL.md` and a brief summary of the records you choose to use. |

The package follows the [Agent Skills specification](https://agentskills.io/specification). The command-line tools have been tested locally. Installation, script execution, and cross-session storage still need to be checked on each client.

Tell the agent what you want to improve. The coach uses your language and updates your setup as your goals change.

> I sit for most of the day. I want to walk for ten minutes at lunch and see how my afternoon energy changes over a month. For now, I only want to record whether I went and how I felt.

Manual logging is enough to get started. Health Auto Export is optional. Try the tool with synthetic data:

```sh
python3 scripts/coach.py --workspace ./demo-state profile
python3 scripts/coach.py --workspace ./demo-state import-hae examples/health-auto-export.synthetic.json --metric sleep_duration --preview
python3 scripts/coach.py --workspace ./demo-state import-hae examples/health-auto-export.synthetic.json --metric sleep_duration
python3 scripts/coach.py --workspace ./demo-state summary --metric sleep_duration --as-of 2026-10-05
```

The tools use Python 3.10+ and the standard library. Choose a private directory outside the skill for real observations. The scripts run locally. Your chosen online agent's data policy applies to any card or summary you share with it. See the [storage and import protocol](references/storage.md) for all commands and supported fields.

When upgrading from Bio-Logic Coach, select your existing private data directory to keep your preferences and observations.

Run `python3 -m unittest discover -s tests` to test the tools. Licensed under [MIT](LICENSE).
