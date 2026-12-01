# 我的教练 · Coach Your Way

[English](README.en.md)

**把手头的记录变成今天就能做的一步。** 告诉 Agent 你想改善什么、平时怎么过、已经记了什么，教练就能给你一组可改的起步目标。每次复盘，它会用你的记录找变化，和你决定下周要不要调、调什么。换目标，原来的记录接着用。

想睡规律一点、吃得更有规律、备战马拉松，或提升自己在意的一项运动表现，都可以从一句话开始。

> 我工作日 7 点起床，最近经常 00:20 才上床。午餐一周大概两天有蔬菜。我想先把睡眠和饮食规律起来。

教练可以建议**工作日 00:00 前上床、有蔬菜的午餐从每周 2 次试到 3 次**，一周后一起看执行情况和早上的精神。你可以接受、把时间改成 00:10，或者先只记睡眠。目标由你确认后保存。

握力、最大摄氧量（VO₂ max）等是选填项。教练会在它们对当前目标有帮助时解释为什么值得测、怎么在相同条件下比较。用手填的睡眠、饮食、活动或主观感受，也能开始复盘。

## 使用流程

从目标出发，按你已有的设备和 App 选数据入口。只记录和当前目标有关的内容。

```mermaid
flowchart TD
    A["说出目标、作息和限制"] --> B["教练给起步建议值<br/>你确认、修改或跳过"]
    B --> C{"有穿戴设备？"}
    C -->|有| D["取设备记录<br/>例如把 Apple Watch 数据同步到 Apple 健康"]
    C -->|无| E["用手机健康记录<br/>或手填睡眠、活动和感受"]
    D --> F{"用 Health Auto Export？"}
    E --> F
    F -->|用| G["V0.1：按需导入 JSON"]
    F -->|不用| H["V0.2：Apple 健康 ZIP/XML<br/>也可用 CSV 或手填"]
    G --> I{"怎么记录饮食？"}
    H --> I
    I -->|用饮食 App| J["分享所需营养汇总<br/>V0.2 也可把导出整理成 CSV"]
    I -->|不用饮食 App| K["用对话手记餐次、份量或饱足感"]
    I -->|暂不关注饮食| L["跳过饮食记录"]
    J --> M["按已确认目标保存记录和来源"]
    K --> M
    L --> M
    M --> N["到复盘日看变化<br/>决定维持还是调整"]
    N -->|按需要修改目标| B
```

## 选择安装包

| 版本 | 数据入口 | 下载 |
|---|---|---|
| **V0.2 无 Health Auto Export** | Apple 健康原生 ZIP 或 XML、标准 CSV、手填 | [v0.2.1 安装包](https://github.com/Ronalci/coach-your-way/releases/download/v0.2.1/coach-your-way-v0.2.1.zip) |
| **V0.1 Health Auto Export 版** | Health Auto Export JSON、手填 | [v0.1.2 安装包](https://github.com/Ronalci/coach-your-way/releases/download/v0.1.2/coach-your-way-v0.1.2.zip) |

从 iPhone「健康」导出原生数据时，打开个人头像并点「导出所有健康数据」，把 ZIP 保存在本地，再选要导入的指标。饮食 App 可以提供汇总，或者把它支持导出的字段整理成 Skill 的标准 CSV。 [Apple 导出说明](https://support.apple.com/en-ca/guide/iphone/iph5ede58c3d/27/ios/27)

## 安装到你的 Agent

下载适合你的 ZIP，解压后保留整个 `coach-your-way/` 目录。

| 客户端 | 安装方式 |
|---|---|
| DeepSeek Harness（DSH） | 将整个目录放到项目的 `.dsh/skills/`，从该项目开始会话。见下面的用法。 |
| Codex | 将目录放到项目的 `.agents/skills/` 或用户技能目录。 |
| Claude Code | 将目录放到项目的 `.claude/skills/` 或 `~/.claude/skills/`。 |
| Kimi Work | 从自定义技能入口上传 ZIP。 |
| TRAE、Grok、豆包工作、WorkBuddy | 在支持自定义技能的版本里尝试导入。只有文件或聊天能力时，可以提供 `SKILL.md` 和你愿意分享的简短摘要。 |

命令行工具已本地验证，各客户端的安装、脚本权限和跨会话保存仍需逐端验证。 [Agent Skills 规范](https://agentskills.io/specification)

### DeepSeek Harness（DSH）

1. 把解压得到的 `coach-your-way/` 放进你想使用的项目，让入口文件位于 `<项目目录>/.dsh/skills/coach-your-way/SKILL.md`。保留同目录的 `references/` 和 `scripts/`。
2. 在 DeepSeek Harness Desktop 中打开这个项目。使用 Web 版时，可以在该项目目录下运行 `npx @deepseek-ai/dsh web` 启动，再在该项目的工作目录中开始会话。Web 启动命令需要 Node.js。
3. 在会话里说「用 coach-your-way 帮我设置目标。我想先把睡觉时间提前一点，这周只记录上床时间和早上的精神。」需要导入时，给它你选定的本地文件，并告诉它要用的指标。

DSH 也识别项目内的 `.agents/skills/`。如果同一项目的多个位置装了同名 Skill，DSH 优先读取 `.dsh/skills/`。 [DeepSeek Harness 官方入门](https://deepseek.com/harness/) · [DSH Skill 发现规则](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.md)

## 用合成数据试跑

在对应安装包的 `coach-your-way/` 目录运行命令。Python 3.10+，脚本只用标准库。可先加 `--preview` 看看会导入多少条记录。

```sh
# V0.2
python3 scripts/coach.py --workspace ./demo-state import-apple-health examples/apple-health.synthetic.xml --metric sleep_duration --preview
python3 scripts/coach.py --workspace ./demo-state import-csv examples/observations.synthetic.csv

# V0.1
python3 scripts/coach.py --workspace ./demo-state import-hae examples/health-auto-export.synthetic.json --metric sleep_duration --preview
```

正式使用时，请在技能目录外选一个私人数据目录。升级时继续使用原目录即可继承目标和记录。复盘重叠的设备或导入数据时，先选定可比较的来源。脚本本地运行，你选择分享给在线 Agent 的摘要适用该客户端的数据政策。 [命令与数据格式](references/storage.md)

运行 `python3 -m unittest discover -s tests` 可验证工具。许可证为 [MIT](LICENSE)。
