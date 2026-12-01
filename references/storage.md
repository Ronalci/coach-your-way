# 本地工具协议

从技能目录运行 `python3 scripts/coach.py --workspace <私有目录> <命令>`。需要 Python 3.10 或更新版本，使用 Python 标准库。Windows 可用 `py -3`。使用用户指定的路径。数据库 `coach.sqlite3` 保存于该路径，适合单个用户或单个使用者档案。并读并写由 SQLite 管理。详情可运行各命令的 `--help`。

## 配置

`profile` 返回版本号（初始为 0）和当前配置。将配置写入 JSON 文件或从标准输入提交，用 `save-profile --expect-revision <revision> <JSON文件或->` 保存。遇到版本冲突时重新读取，根据用户意图合并。运行 Skill 的 Agent 负责将自然语言转为配置。

```json
{
  "goals": [
    {
      "name": "上下班路上的坡可以连续骑完",
      "target": "跟踪三个月后同一坡段能否全程骑完",
      "metrics": ["hill_stops", "hill_effort"]
    }
  ],
  "guardrails": ["每周至少留一天休息"],
  "constraints": ["工作日每次至多三十分钟"],
  "review_days": 7
}
```

`goals` 按优先级排列，可为空。每个目标含 `name` 和 `metrics`，可附 `target` 和 `rules`（字符串数组）。`active` 默认为 `true`，暂停时设为 `false`，恢复时设回 `true`。底线、约束为可选字符串数组。复盘间隔可选，默认为七天。自定义指标键使用小写英文、数字和下划线，以小写字母开头。启用中目标的指标决定摘要默认展示范围。

## 写入和摘要

`log <JSON文件或->` 接受一条或一组记录，每条格式如下。

```json
{"id": "hill-2026-10-05-stops", "day": "2026-10-05", "metric": "hill_stops", "value": 1, "unit": "次"}
```

日期是用户当地日历日期。值可为数值、布尔值或文本。单位可为空。每条的可选 `id` 便于重试和更正原记录，省略时同内容的再次提交会去重。当天同指标有多笔完全相同的独立事件时，为每笔提供不同 ID。

- `summary` 返回当前复盘周期内的近期记录。可用 `--days 14` 指定窗口长度。窗口按日历日期计算，终点默认使用执行机器日期，跨时区或复盘指定日期时传入 `--as-of YYYY-MM-DD`。
- `summary --metric hill_stops --metric hill_effort` 指定一次查询范围。`summary --all` 查询当前窗口的全部指标。输出中的记录是明细，设备来源有可能重叠。
- 摘要含完整教练配置。用 `--observations-only` 省略配置，共享前预览所选记录及其来源。
- 切换目标只改配置。用相同指标键可以继续观察历史记录，并保留暂未选用的指标。

## Health Auto Export

先选择 JSON、Workout Export Version 2 和日级睡眠汇总。步骤见 [JSON 导出说明](https://help.healthyapps.dev/en/health-auto-export/export-format/)。导入必须指定文件和重复的 `--metric` 选项。加 `--preview` 可以先看各字段的可导入条数与跳过计数。一次只导入主动选取的指标。对于步数，推荐单一来源的日汇总。混用日报、小时或分钟文件时，其步数明细可能重叠，复盘前先明确口径。

| 键 | 来源与单位 |
|---|---|
| `body_weight` | 体重。kg、lb 等按 kg 统一 |
| `resting_heart_rate` | 静息心率，bpm |
| `vo2_max` | 最大摄氧量，mL/kg/min |
| `steps` | 每个导出分组的步数，count |
| `sleep_duration` | 睡眠日汇总的总睡眠，min |
| `sleep_start`、`sleep_end` | 实际睡眠开始与结束，当地 HH:mm，夜间记录归到醒来日 |
| `workout_duration` | Workout v2 duration，秒转分钟 |
| `workout_distance` | Workout v2 结构化 distance，统一为 km |
| `workout_avg_heart_rate` | Workout v2 平均心率，bpm |

导入保留数据时间和运动类型，按来源标识及时间或训练 ID 去重。重复导入同口径数据可刷新该条记录。不同设备或有重叠的导出粒度需在分析时辨别。工具只读取列出的字段，错误日志仅列计数或失败类别。记录一项新指标时优先查看 `summary` 已有的键，避免同义重复。
