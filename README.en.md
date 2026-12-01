# Coach Your Way

[简体中文](README.md)

**Tell the coach what you want to improve. Get a next step you can take today.** Your agent uses your routine and the records you already have to suggest editable starting targets. At each review, it uses your observations to show what changed and help you decide what to adjust. Your records carry over when you change goals.

Start with better sleep, more regular meals, a marathon, or any performance measure you care about.

> I get up at 7 on workdays and usually go to bed at 12:20 a.m. I have vegetables at lunch about twice a week. I'd like to make sleep and meals more regular.

The coach might suggest **getting to bed by midnight on workdays and aiming for three lunches with vegetables this week**, then checking how it went and how you felt in the mornings. Accept those targets, change bedtime to 12:10, or track sleep alone. You confirm what gets saved.

Grip strength and VO₂ max are optional. The coach can explain when a measurement would help and how to compare readings. You can start a review with manual records of sleep, food, activity, or how you felt.

## How it works

Start with your goal. Choose the input paths that fit your devices, apps, and interests.

```mermaid
flowchart TD
    A["Describe your goal, routine, and constraints"] --> B["Get starting targets<br/>Keep, edit, or skip them"]
    B --> C{"Use a wearable?"}
    C -->|Yes| D["Use its records<br/>For example, sync Apple Watch to Apple Health"]
    C -->|No| E["Use phone health data<br/>or log observations by hand"]
    D --> F{"Use Health Auto Export?"}
    E --> F
    F -->|Yes| G["V0.1: import selected JSON metrics"]
    F -->|No| H["V0.2: Apple Health ZIP/XML<br/>CSV or manual entries"]
    G --> I{"Track food?"}
    H --> I
    I -->|With a food app| J["Share a relevant nutrition summary<br/>or map an export to CSV in V0.2"]
    I -->|Without a food app| K["Log meals, portions, or fullness in chat"]
    I -->|Skip food| L["Continue with your other goals"]
    J --> M["Save confirmed targets and sourced records"]
    K --> M
    L --> M
    M --> N["Review what changed<br/>Keep or adjust the plan"]
    N -->|When goals change| B
```

## Choose a package

| Edition | Data sources | Download |
|---|---|---|
| **V0.2 standalone edition** | Native Apple Health ZIP or XML, standard CSV, manual entries | [v0.2.1 skill ZIP](https://github.com/Ronalci/coach-your-way/releases/download/v0.2.1/coach-your-way-v0.2.1.zip) |
| **V0.1 Health Auto Export edition** | Health Auto Export JSON, manual entries | [v0.1.2 skill ZIP](https://github.com/Ronalci/coach-your-way/releases/download/v0.1.2/coach-your-way-v0.1.2.zip) |

For a native Apple Health export, open your profile in the iPhone Health app, choose Export All Health Data, and save the ZIP locally. Select the metrics to import. For food apps, share a summary or map the fields provided by the app to the skill's standard CSV. [Apple's export guide](https://support.apple.com/en-ca/guide/iphone/iph5ede58c3d/27/ios/27)

## Install in your agent

Download the ZIP for your data source and extract the complete `coach-your-way/` folder.

| Client | Installation |
|---|---|
| DeepSeek Harness (DSH) | Put the folder in your project's `.dsh/skills/` and start a session in that project. See the steps below. |
| Codex | Copy the folder into the project's `.agents/skills/` or the user skill directory. |
| Claude Code | Copy the folder into the project's `.claude/skills/` or `~/.claude/skills/`. |
| Kimi Work | Upload the ZIP through the custom skills interface. |
| TRAE, Grok, Doubao Work, and WorkBuddy | Try importing it in a version that supports custom skills. In file or chat-only environments, share `SKILL.md` and a short summary of the records you choose to use. |

The command-line tools have been tested locally. Installation, script permissions, and cross-session storage still need to be checked in each client. [Agent Skills specification](https://agentskills.io/specification)

### DeepSeek Harness (DSH)

1. Put the extracted `coach-your-way/` folder in the project you want to use. The entry point should be `<project>/.dsh/skills/coach-your-way/SKILL.md`. Keep its `references/` and `scripts/` alongside it.
2. Open the project in DeepSeek Harness Desktop. For the web edition, run `npx @deepseek-ai/dsh web` from that project and start a session with the project as its working directory. The command needs Node.js.
3. Ask “Use coach-your-way to help me move bedtime earlier. This week I only want to log when I went to bed and how I felt in the morning.” To import observations, select a local file and tell the coach which metrics to use.

DSH also discovers project skills in `.agents/skills/`. When both project locations have a skill of the same name, DSH checks `.dsh/skills/` first. [Official DeepSeek Harness getting started](https://deepseek.com/en/harness/) · [DSH skill discovery rules](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.md)

## Try with synthetic data

Run these commands in the extracted `coach-your-way/` folder for your edition. The tools need Python 3.10+ and use the standard library. Add `--preview` to check counts before saving.

```sh
# V0.2
python3 scripts/coach.py --workspace ./demo-state import-apple-health examples/apple-health.synthetic.xml --metric sleep_duration --preview
python3 scripts/coach.py --workspace ./demo-state import-csv examples/observations.synthetic.csv

# V0.1
python3 scripts/coach.py --workspace ./demo-state import-hae examples/health-auto-export.synthetic.json --metric sleep_duration --preview
```

Choose a private data directory outside the skill and keep using it when upgrading. Choose a comparable source for reviews of overlapping device or import data. The scripts run locally. Your chosen online agent's data policy applies to the summaries you choose to share. [Commands and data formats](references/storage.md)

Run `python3 -m unittest discover -s tests` to check the tools. Licensed under [MIT](LICENSE).
