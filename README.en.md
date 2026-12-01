# Coach Your Way

[简体中文](README.md)

Configure a health and fitness coach in the AI agent you already use. Start with one habit, track a training goal, or connect several priorities. Pick your own measures of progress and change goals over time while keeping your observations.

## Install and try

Choose a ZIP for your preferred data source and keep `SKILL.md`, `references/`, and `scripts/` together.

| Edition | Data sources | Download |
|---|---|---|
| **V0.2 standalone edition** | Native Apple Health ZIP or XML, standard CSV, manual entries | [v0.2.0 skill ZIP](https://github.com/Ronalci/coach-your-way/releases/download/v0.2.0/coach-your-way-v0.2.0.zip) |
| **V0.1 Health Auto Export edition** | Health Auto Export JSON, manual entries | [v0.1.1 skill ZIP](https://github.com/Ronalci/coach-your-way/releases/download/v0.1.1/coach-your-way-v0.1.1.zip) |

| Client | Installation |
|---|---|
| Codex | Copy `coach-your-way/` into the project's `.agents/skills/` or the user skill directory. |
| Claude Code | Copy it into the project's `.claude/skills/` or `~/.claude/skills/`. |
| Kimi Work | Upload the ZIP through its custom skills interface. |
| TRAE, Grok, Doubao Work, and WorkBuddy | Try importing it through the custom skills interface. For file or chat-only environments, share `SKILL.md` and a brief summary of the records you choose to use. |

The package follows the [Agent Skills specification](https://agentskills.io/specification). The command-line tools have been tested locally. Installation, script execution, and cross-session storage still need to be checked on each client.

Tell the agent what you want to improve. The coach uses your language and updates your setup as your goals change.

> I sit for most of the day. I want to walk for ten minutes at lunch and see how my afternoon energy changes over a month. For now, I only want to record whether I went and how I felt.

Manual logging is enough to get started. To use a native Apple Health export with V0.2, open your profile in the iPhone Health app, tap Export All Health Data, and save the ZIP locally. Choose the metrics you want to import. [Apple's export guide](https://support.apple.com/en-ca/guide/iphone/iph5ede58c3d/27/ios/27)

Try the tools with synthetic data.

```sh
python3 scripts/coach.py --workspace ./demo-state profile
python3 scripts/coach.py --workspace ./demo-state import-apple-health examples/apple-health.synthetic.xml --metric sleep_duration --preview
python3 scripts/coach.py --workspace ./demo-state import-apple-health examples/apple-health.synthetic.xml --metric sleep_duration
python3 scripts/coach.py --workspace ./demo-state import-csv examples/observations.synthetic.csv
python3 scripts/coach.py --workspace ./demo-state summary --metric sleep_duration --as-of 2026-10-05
```

The tools use Python 3.10+ and the standard library. Choose a private directory outside the skill for real observations. The scripts run locally. Your chosen online agent's data policy applies to any card or summary you share with it. See the [storage and import protocol](references/storage.md) for all commands and supported fields.

When upgrading from V0.1 or Bio-Logic Coach, select your existing private data directory to keep your preferences and observations. Native Apple Health and Health Auto Export records keep their respective sources. Choose one source for each comparison when the observations overlap.

Run `python3 -m unittest discover -s tests` to test the tools. Licensed under [MIT](LICENSE).
