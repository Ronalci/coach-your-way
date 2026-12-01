# 我的教练 · Coach Your Way

[English](README.en.md)

用自己的话设定目标，让常用的 AI Agent 成为你的健康与运动教练。可以从记录睡眠、饮食或活动开始，也可以备战马拉松、提升力量，或观察自己定义的指标。目标、优先级和底线随时可改，历史记录可以继续用。

## 安装与试用

从发布页下载技能 ZIP 并保留其中的 `SKILL.md`、`references/` 和 `scripts/`。 [下载技能 ZIP](https://github.com/Ronalci/coach-your-way/releases/latest)

| 客户端 | 安装入口 |
|---|---|
| Codex | 将 `coach-your-way/` 放到项目的 `.agents/skills/` 或用户技能目录。 |
| Claude Code | 将目录放到项目的 `.claude/skills/` 或 `~/.claude/skills/`。 |
| Kimi Work | 从自定义技能入口上传 ZIP。 |
| TRAE、Grok、豆包工作、WorkBuddy | 从自定义技能入口尝试导入。仅支持文件或聊天时，可以把 `SKILL.md` 和愿意分享的摘要交给 Agent。 |

技能包采用 [Agent Skills 规范](https://agentskills.io/specification)。CLI 已在本地验证，客户端安装、执行脚本和跨会话保存取决于各客户端的能力，仍需逐端试装。

打开 Agent，说一句你想改善的事。教练会用你的语言回复，你可以随时修改目标。

> 我坐得太久，想在午休走十分钟，一个月后看看下午会不会更有精神。先只记录有没有走和主观精神评分。

手填即可开始。Health Auto Export 是可选数据源。你也可以先试用合成数据：

```sh
python3 scripts/coach.py --workspace ./demo-state profile
python3 scripts/coach.py --workspace ./demo-state import-hae examples/health-auto-export.synthetic.json --metric sleep_duration --preview
python3 scripts/coach.py --workspace ./demo-state import-hae examples/health-auto-export.synthetic.json --metric sleep_duration
python3 scripts/coach.py --workspace ./demo-state summary --metric sleep_duration --as-of 2026-10-05
```

Python 3.10+，只用标准库。真实使用时，请选择技能目录之外的私人数据目录。脚本本地运行。在线 Agent 对你选择分享的卡片和摘要适用该客户端的数据政策。详细命令和字段见 [本地工具协议（英文）](references/storage.md)。

从 Bio-Logic Coach 升级时，选用原来的私人数据目录即可继承配置和记录。

运行 `python3 -m unittest discover -s tests` 可验证工具。许可证为 [MIT](LICENSE)。
