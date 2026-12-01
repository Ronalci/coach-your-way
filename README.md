# Bio-Logic Coach

用自己的话设定目标，让常用的 AI Agent 成为你的健康与运动教练。你可以先从作息、饮食、日常活动等一件事开始，也可以同时管理训练表现、耐力、力量或自己的专项指标。目标、优先级和底线随时可改，之前的记录继续可用。

这是 V0.1 的 Agent Skill。手填即可开始，Health Auto Export JSON 是可选数据入口。代码和示例中使用合成数据。

## 安装

下载技能目录并保留其中的 `SKILL.md`、`references/` 和 `scripts/`。根据使用的客户端安装。

| 客户端 | 安装入口 |
|---|---|
| Codex | 将 `bio-logic-coach/` 放入项目的 `.agents/skills/` 或用户技能目录。 |
| Claude Code | 将目录放入项目的 `.claude/skills/` 或 `~/.claude/skills/`。 |
| Kimi Work | 用自定义技能入口上传技能 ZIP。 |
| TRAE、Grok、豆包工作、WorkBuddy | 在支持自定义技能的版本中尝试导入技能包。只支持文件或聊天时，使用下方的纯文本方式。 |

安装建议参考客户端和 [Agent Skills 规范](https://agentskills.io/specification)。兼容性取决于当前客户端的技能导入、脚本执行和文件权限。V0.1 的 CLI 已在本地验证，各客户端仍需逐端试装。

在 Agent 里说一句你想改善的事。

> 我坐得太久，想用午休十分钟活动一下，月底看看下午会不会更有精神。只记录出勤和精神评分。

你能继续用自然语言改目标，例如「周末不安排」「每两周复盘」「加入一个骑车通勤的目标」。没有脚本能力时，给 Agent `SKILL.md` 和你希望它读取的配置卡或精简日志。文件状态由你的客户端决定。

## 用合成数据试跑

需要 Python 3.10+，脚本只用标准库。在技能目录运行以下命令。

```sh
python3 scripts/coach.py --workspace ./demo-state profile
python3 scripts/coach.py --workspace ./demo-state import-hae examples/health-auto-export.synthetic.json --metric sleep_duration --metric sleep_start --metric sleep_end --preview
python3 scripts/coach.py --workspace ./demo-state import-hae examples/health-auto-export.synthetic.json --metric sleep_duration --metric sleep_start --metric sleep_end
python3 scripts/coach.py --workspace ./demo-state summary --metric sleep_duration --as-of 2026-10-05
```

真实使用时选择技能目录之外的私人数据目录。详细说明见 [本地工具协议](references/storage.md)。Health Auto Export 建议先选 JSON、Workout Export Version 2、日级睡眠汇总，再在本地预览想导入的字段。导入脚本在本地执行，无网络调用。若使用在线 Agent，发送的配置卡和摘要由该客户端按自身的数据政策处理。

## 验证与许可证

`python3 -m unittest discover -s tests` 运行端到端测试。

MIT
