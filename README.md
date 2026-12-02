# 我的教练 · Coach Your Way

[English](README.en.md)

我做了一个自己平时会用的 Skill，整理出来给大家试试。

这个 Skill 提供了一套教练框架。你告诉 AI 你现在想改善什么，比如睡得规律一点、吃得更有规律，或者准备一场马拉松。它会根据你的作息和已有记录，给你一个可以自己改的起步目标，再用接下来的记录跟你一起看，下一步要怎么调。

如果想一起看饮食，可以说说你平时怎么吃。比如一天通常吃几顿、哪顿常叫外卖、工作忙的时候会不会漏餐。先说你最想改的那一点就行。

> 比如我工作日 7 点起床，最近经常 00:20 才上床，午餐一周大概两天有蔬菜。教练可以建议先试工作日 00:00 前上床、这周三顿午餐加蔬菜。我也可以改成 00:10，或者这周先只管睡眠。

三围（胸围、腰围、臀围）、握力、最大摄氧量都可以选着记。比如你只想看腰围的变化，那就只记腰围。你想了解的话，教练可以解释怎么测、怎么比较。平时手头有什么记录，就从什么开始。

## 我是怎么用的

我自己用的是 Apple Watch + Health Auto Export 这条路。现在我给自己的目标排的是 **减脂 > 运动表现 > 最大摄氧量 > 力量**。复盘时我会一起看体重趋势和训练表现，再决定下一步要不要调。

1. **Apple Watch 负责记一部分。** 睡眠、活动和训练记录进 Apple 健康，我用 Health Auto Export 把同步到的记录交给教练。饮食或者当天训练的感受，如果有需要，我就在对话里补一句。
2. **每天开一个新的 Codex 对话。** 我让它先读本地保存的目标和最近几天的记录，再聊今天怎么练、吃得怎么样，或者有什么需要调整。当天确认过的记录写回本地，第二天开新对话也能接着用。
3. **晚上做一次复盘。** 我在 Codex 里设了一个晚间任务，回看当天的记录，顺手计划明天。这是我会用的一句提示。

   > 用 coach-your-way 看一下我今天的记录，跟最近几天比一比。明天的训练和饮食照原计划走，还是有什么值得调一下？聊完帮我把确认过的记录存下来。

你的目标和顺序可以自己定。如果只想把睡觉时间稳下来，也可以只记上床时间和第二天的精神状态。

## 选一个版本

| 版本 | 怎么给教练数据 | 安装包 |
|---|---|---|
| **V0.2 无 Health Auto Export** | **发截图或直接说。** 睡眠、训练、饮食记录在手机上有现成页面，就截图发给支持图片的 AI。它读出相关数字，你确认一下就能记。也可以直接在对话里手填。 | [下载 v0.2.3](https://github.com/Ronalci/coach-your-way/releases/download/v0.2.3/coach-your-way-v0.2.3.zip) |
| **V0.1 Health Auto Export 自动化版** | **Apple Watch → Apple 健康 → Health Auto Export → 教练。** 用一次配置把数据自动导出到 iCloud Drive。之后问教练今天怎么练、或者做周复盘时，它会从本地同步目录读取新数据。已同步的指标不用再填一遍或上传截图。 | [下载 v0.1.4](https://github.com/Ronalci/coach-your-way/releases/download/v0.1.4/coach-your-way-v0.1.4.zip) |

用 V0.2，可以直接说「这是我昨晚的睡眠截图，帮我确认是几小时，记下来，其他指标先跳过」。用 V0.1，先把 Health Auto Export 自动化目录和想跟踪的指标告诉教练。这个入口需要 Agent 能读本地文件和运行 Python，自动导出的文件何时到达由 iOS 调度。 [Health Auto Export 一次配置](references/health-auto-export-setup.md)

## 整个流程怎么走

```mermaid
flowchart TD
    A["告诉教练你的目标、作息和限制<br/>想看饮食时，说说平时怎么吃"] --> B["教练给起步建议<br/>你可以确认、修改或跳过"]
    B --> C{"用穿戴设备吗？"}
    C -->|用| D["用已有穿戴记录<br/>如 Apple Watch 同步到 Apple 健康"]
    C -->|不用| E["用手机上已有的数据<br/>或记录自己的观察"]
    D --> F{"用 Health Auto Export 吗？"}
    E --> F
    F -->|用| G["V0.1：自动导出到 iCloud Drive<br/>教练在复盘时读本地同步文件"]
    F -->|不用| H["V0.2：截图给 AI 读<br/>或在对话里手填"]
    G --> I{"这次怎么记饮食？"}
    H --> I
    I -->|用饮食 App| J["V0.1 可同步已写入 Apple 健康的营养数据<br/>也可以分享 App 截图或汇总"]
    I -->|不用饮食 App| K["需要时说一下餐次、份量或感受"]
    I -->|暂不关注饮食| L["继续关注其他目标"]
    J --> M["保存确认过的目标和相关记录"]
    K --> M
    L --> M
    M --> N["复盘，看变化，再决定怎么调"]
    N -->|想换目标或调整指标| B
```

## 装进你平时用的 Agent

下载并解压，保留整个 `coach-your-way/` 目录。安装后，说「用 coach-your-way 帮我看看，我想先把睡觉时间提前一点」。

| Agent | 怎么装 |
|---|---|
| Codex | 放到项目的 `.agents/skills/` 或用户技能目录。 |
| Claude Code | 放到项目的 `.claude/skills/` 或 `~/.claude/skills/`。 |
| DeepSeek Harness（DSH） | 放到项目的 `.dsh/skills/`，让 `SKILL.md` 位于 `.dsh/skills/coach-your-way/`。Desktop 打开该项目，Web 可用 `npx @deepseek-ai/dsh web` 启动。 |
| TRAE | 从 Agent Skills 的导入入口添加技能目录。 |
| Kimi Work | 从自定义技能入口上传 ZIP。 |
| Grok | 在支持自定义 Skills 的客户端添加技能。 |
| 豆包工作 | 从「技能」入口导入本地技能。 |
| WorkBuddy | 从自定义技能入口上传本地技能包。 |

如果客户端只有聊天能力，可以把 `SKILL.md` 和你想给它的记录交给 AI。命令行工具已在本地验证，客户端的图片、脚本和跨会话能力取决于你用的版本。 [Agent Skills 规范](https://agentskills.io/specification) · [DeepSeek Harness 官方说明](https://deepseek.com/harness/) · [DSH Skill 目录规则](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.md)

## 后面还想做什么

这个 Skill 我会继续用。顺着自己平时用下来觉得麻烦的地方，还有几件事想做。

- **做个 iPhone App，先接 Apple Watch。** 我想让 App 直接从 Apple 健康读数据，再交给教练。之后加上饮食、饮水、服药和注射记录，看看能不能少开几个 App。
- **多接几种设备。** 想先试小米、OPPO、华为，再看看高驰、松拓这些运动手表的数据能接到什么程度。大家手上的设备不一样，都能用起来就更好了。
- **拍一组力量训练，少记几笔。** 比如拍一组杠铃深蹲或哑铃卧推，填一下动作和重量，看看能不能自动数次数、算每次的速度。功率能估得多准，得先拿实测数据对一对。
- **有机会也想试试做硬件。** 一个想法是戴眼镜就能更方便地记一餐，另一个是做个测杠铃速度的 VBT 小设备。先做原型试试，如果真有人想用，再看看能不能众筹。

如果你也想用其中哪一项，可以告诉我你现在怎么做、哪一步最麻烦。我也想听听大家会先做哪个。

## 改完欢迎来聊

这个 Skill 可以按你自己的习惯改。想只看睡眠、换个指标，或者改一下复盘的写法，都可以从 [SKILL.md](SKILL.md) 改起。

改完欢迎来跟我聊，也可以直接发 PR。告诉我你平时怎么用、改了哪段、试下来顺不顺。我也想看看大家会把它改成什么样。 [开个 Issue](https://github.com/Ronalci/coach-your-way/issues/new) · [提交 PR](https://github.com/Ronalci/coach-your-way/pulls)

已有 Apple 健康 ZIP/XML 或标准 CSV 的用户，也可以用 V0.2 的本地导入命令。换版本时，把原来的私人数据目录交给新版本，已有目标和记录就能接着用。本地工具需要 Python 3.10+。 [命令与数据格式](references/storage.md) · [MIT 许可证](LICENSE)
