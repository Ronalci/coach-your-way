# Coach Your Way

[简体中文](README.md)

I made this skill for myself and put it here so you can try it too.

It gives your AI a coaching framework. Tell it what you want to improve, whether that's getting to bed earlier, eating more regular meals, or preparing for a marathon. It uses your routine and the records you have to suggest a starting target you can edit. When you check in again, you can look at what changed and decide what to try next.

If you want help with food, describe a typical day. How many meals do you usually have? When do you get takeout or skip a meal because work gets busy? Start with the one thing you want to change.

> Say I get up at 7 on workdays, usually get to bed at 12:20 a.m., and have vegetables with lunch twice a week. The coach might suggest bedtime by midnight on workdays and three lunches with vegetables this week. I can change that to 12:10 a.m. or just focus on sleep for now.

Chest, waist, and hip circumference, grip strength, and VO₂ max are optional. If you only want to track your waist, record just that. The coach can explain how to measure and compare readings. Start with whatever information you already have.

## How I use it

I use an Apple Watch with Health Auto Export. My current priorities, in order, are **fat loss, athletic performance, VO₂ max, and strength**. When I review my progress, I look at my weight trend alongside how training has been going before deciding what to change.

1. **I let the Apple Watch do some of the logging.** Sleep, activity, and workouts go into Apple Health, and I use Health Auto Export to pass the synced records to the coach. When it helps, I add a line in chat about what I ate or how a workout felt.
2. **I start a fresh Codex chat each day.** I ask it to read my saved goals and the last few days of records first. Then we talk through training, food, or anything I might want to adjust that day. We save the records I've confirmed locally so the next chat can pick up where I left off.
3. **I review the day in the evening.** I set up an evening task in Codex to look back at the day's records and plan for tomorrow. I use prompts like this one.

   > Use coach-your-way to look at today's records and compare them with the last few days. Does it make sense to stick with tomorrow's training and food plan? Save the entries we confirm.

You can pick your own goals and put them in whatever order makes sense to you. If all you want is a more consistent bedtime, you could start by logging when you went to bed and how you felt the next day.

## Choose an edition

| Edition | How the coach gets your data | Download |
|---|---|---|
| **V0.2 without Health Auto Export** | **Send a screenshot or tell the coach what to log.** An image-capable agent can read the relevant values from a sleep, workout, or food screenshot for you to confirm. You can also type a record in chat. | [Download v0.2.3](https://github.com/Ronalci/coach-your-way/releases/download/v0.2.3/coach-your-way-v0.2.3.zip) |
| **V0.1 Health Auto Export automation** | **Apple Watch → Apple Health → Health Auto Export → coach.** Set up the iCloud Drive automation once. When you ask the coach for a daily update or review, it reads new files from the local synced folder. The selected synced measurements are ready to use without re-entry or screenshots. | [Download v0.1.4](https://github.com/Ronalci/coach-your-way/releases/download/v0.1.4/coach-your-way-v0.1.4.zip) |

For V0.2, try “Read this screenshot of last night's sleep and log the duration once I've checked it. Skip the other metrics.” For V0.1, give your agent the automation folder and the metrics you want once. The automation needs agent access to local files and Python. iOS controls when background exports arrive. [One-time Health Auto Export setup](references/health-auto-export-setup.md)

## How it works

```mermaid
flowchart TD
    A["Share your goals, routine, and constraints<br/>Describe how you eat if food is relevant"] --> B["Get starting targets<br/>Keep, change, or skip them"]
    B --> C{"Use a wearable?"}
    C -->|Yes| D["Use its records<br/>For example, sync Apple Watch to Apple Health"]
    C -->|No| E["Use phone data or personal observations"]
    D --> F{"Use Health Auto Export?"}
    E --> F
    F -->|Yes| G["V0.1: export to iCloud Drive automatically<br/>The coach reads local synced files at review"]
    F -->|No| H["V0.2: send a screenshot<br/>or type entries in chat"]
    G --> I{"How do you track food?"}
    H --> I
    I -->|With a food app| J["V0.1 can sync nutrition written to Apple Health<br/>or share an app screenshot or summary"]
    I -->|Without a food app| K["Log meals, portions, or how you felt as needed"]
    I -->|Skip food| L["Continue with your other goals"]
    J --> M["Save confirmed goals and relevant records"]
    K --> M
    L --> M
    M --> N["Review what changed and decide what to adjust"]
    N -->|Change goals or metrics| B
```

## Install in your agent

Download and extract the complete `coach-your-way/` folder. Then ask “Use coach-your-way to help me move my bedtime earlier.”

| Agent | Installation |
|---|---|
| Codex | Put the folder in the project's `.agents/skills/` or the user skill directory. |
| Claude Code | Put it in the project's `.claude/skills/` or `~/.claude/skills/`. |
| DeepSeek Harness (DSH) | Put it in the project's `.dsh/skills/` so `SKILL.md` is inside `.dsh/skills/coach-your-way/`. Open the project in Desktop or use `npx @deepseek-ai/dsh web` to start the web edition. |
| TRAE | Add the folder through the Agent Skills import interface. |
| Kimi Work | Upload the ZIP through its custom skill interface. |
| Grok | Add it in a client that supports custom Skills. |
| Doubao Work | Import the local skill from the Skills section. |
| WorkBuddy | Upload the local package from its custom skills interface. |

For chat-only clients, share `SKILL.md` and the records you want to use. The command-line tools have been tested locally. Image input, scripting, and cross-session storage depend on your client. [Agent Skills specification](https://agentskills.io/specification) · [DeepSeek Harness](https://deepseek.com/en/harness/) · [DSH skill discovery](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.md)

## What I'd like to build next

I'll keep using this skill myself. A few things I'd like to try come from parts of my own routine that still take more work than I'd like.

- **Build an iPhone app, starting with Apple Watch.** I'd like the app to read Apple Health and make those records available to the coach. Then I'd add logs for food, water, medication, and injections, so I can see how much of my routine can fit in one app.
- **Connect more devices.** I'd start with Xiaomi, OPPO, and Huawei, then see what I can bring in from sports watches such as COROS and Suunto.
- **Record a strength set with a video.** Film a barbell squat or a dumbbell bench press, enter the movement and weight, and see whether the app can count reps and estimate the speed of each one. I'd compare power estimates with measurements before adding them.
- **Try a couple of hardware ideas.** One is glasses that make meals easier to log. The other is a small velocity-based training device that measures bar speed. I'd try prototypes first and consider crowdfunding if people want to use them.

If one of these sounds useful, tell me how you do it today and which part takes the most work. I'd like to hear what you'd build first.

## Tell me what you change

Change the skill to fit how you work. Start in [SKILL.md](SKILL.md) to track just sleep, pick a different measure, or change how the coach writes a review.

I'd like to see how you use it and what you change. Open an issue to talk it through or send a pull request. Tell me what you were trying to do and how it went. [Open an issue](https://github.com/Ronalci/coach-your-way/issues/new) · [Send a pull request](https://github.com/Ronalci/coach-your-way/pulls)

If you already have an Apple Health ZIP/XML or standard CSV, V0.2 also includes local import commands. Use the same private data directory when switching editions to keep your goals and records. The local tools require Python 3.10+. [Commands and data formats](references/storage.md) · [MIT license](LICENSE)
