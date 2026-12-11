# 参数取值来源

> 示例值保留真实结构、非实值。`--workspace-id` 受平台限制（非默认空间的监控请求会返回默认空间数据，见 SKILL.md 步骤 4）：只汇总能独立查询的空间。`--timeout 45` 为本链路统一请求超时（秒），非本案例特有风险值。

| 参数 | 示例值 | 获取位置 |
|---|---|---|
| `--model` | `<model-name>-<12位hex>` | 步骤 1 `bl monitor models` 的 model 列（可能带账号专属哈希后缀，复制全名） |
| `--days` / `--hours` | `30` / `168` | 研判窗口（本包约定 ≤30 天；CLI 本身不设上限）；审计日志最多 168 小时 |
| `--metric` | `model_call_count`、`model_call_failed_count`、`model_call_429_count` | 指标名清单见官方「用量统计与性能监控」文档（链接在定性判据表的白名单节） |
| `--step` | `86400` / `3600` | 单位秒；取值 60 / 3600 / 86400（默认按时间窗自动，2.15.0 help 一致） |
| `--start-time` / `--end-time` | `2026-09-15T00:00:00+08:00` | ISO 带时区（或毫秒时间戳）；锁定峰值日后再查小时级 |
| `--status-code` | `CLIENT_ERROR` | 枚举 SUCCESS / CLIENT_ERROR（4xx）/ SERVER_ERROR（5xx）/ CANCEL；支持逗号分隔多值（如 `CLIENT_ERROR,SERVER_ERROR`），斜杠写法会报错 |
| `--max-results` | `3` | 采样条数；默认 20 行 |
| `--request-id` | 采样行 requestId 列 | 步骤 3 `bl log inference list` 返回 |
| `--workspace-id` | `ws-<workspace-id>` | `bl workspace list` 或控制台业务空间页；不传 = 默认空间 |
| `--period` | `5` | `bl quota check` 专用：查询最近 N 分钟（默认 2）；注意是瞬时值，口径见步骤 4 |
| `--output` | `json` | agent 用 json；人读加 `--output text`（非交互默认 json） |

## 窗口与时间约定

- 研判窗口建议 30 天（源案例端到端档位）；更快体检可缩到 7 天，链路不变；
- 审计/推理日志保留期最多 168 小时：`--hours` 超过无益，失败在保留期外按"证据止于错误码粒度"处理；
- 所有显式时间建议带 `+08:00`，不带时区按运行机器本地时区解释（非东八区机器会与北京时间偏移）。
