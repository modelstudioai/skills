# model monitoring

百炼平台的模型监控体系覆盖用量统计、实时监控、告警和日志四个维度，帮助开发者掌握模型调用规模、健康度与成本。所有功能均在控制台「运维管理」下按[业务空间隔离](../concepts/workspace-isolation.md)，支持将监控数据和日志投递至云监控 Prometheus 实例或 SLS 日志库以对接自有运维系统。

## 功能概览

| 功能 | 用途 | 入口 |
|------|------|------|
| [模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md) | Token/图片/视频等用量统计与费用核对 | 控制台 > 费用成本 > 模型用量 |
| [模型监控](../../raw/model-user-guide/model-monitoring/model-telemetry.md) | 实时调用次数、失败率、延时等指标图表 | 控制台 > 运维管理 > 模型监控 |
| [模型告警](../../raw/model-user-guide/model-monitoring/model-alert.md) | 基于监控指标配置阈值告警并通知联系人 | 控制台 > 运维管理 > 模型告警 |
| [模型日志](../../raw/model-user-guide/model-monitoring/model-log.md) | 审计日志（默认开启）与推理日志（含 Prompt/Response） | 控制台 > 运维管理 > 模型日志 |

> **注意**：语音、图片、视频生成及三方直连等部分模型不支持监控与告警，具体以控制台为准。

## 关键监控指标

详情页分「调用统计」和「性能指标」两个页签，核心指标如下：

| 指标 | 含义 | 支持告警 |
|------|------|----------|
| 调用次数 / 调用量(Token) | 总调用次数与 Token 总量 | ✅ |
| 失败次数 / 失败率 | 调用失败数及占比 | ✅ |
| 限流错误次数 | 429 触发次数 | ✅ |
| 调用时长 / 首Token延时 | 端到端耗时与首 Token 延迟（提供 P50/P95/P99） | ✅ |
| 非首Token延时 / TPS | 后续 Token 平均耗时与输出速度 | ❌ |
| RPM / TPM | 每分钟请求数 / Token 数 | ❌ |
| 缓存命中量 / 命中率 | 上下文缓存命中 Token 数及占比 | ❌ |
| 内容安全错误次数 | 内容安全拦截次数 | ❌ |

排查建议：失败突增关注**失败次数 + 限流错误次数 + 失败率**；性能退化关注**首Token延时 + 调用时长**的持续上升趋势。

## 使用方式

### 1. 查看用量与费用

在[模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md)页面按分钟/小时/天/月查看，支持按模型、API Key、业务空间、地域、规格等维度分组筛选。数据按业务空间统计，不支持账号维度汇总（需导出账单）。

- 调用次数延迟约 1 分钟，Token 用量延迟约 10 分钟
- 批量离线/在线推理不展示调用次数
- 仅支持查询 2026 年 9 月及之后的数据，更早数据请通过费用中心查看

### 2. 配置告警

首次配置路径：**授权云监控服务角色** → 创建告警规则（选择模板、填写字段）→ 配置通知对象与时段。

系统预置 12 条告警模板，覆盖常见场景：

```
模型调用失败次数 1分钟内 > 10次
模型调用失败占比 1分钟内 > 1%
模型调用429次数 1分钟内 > 10次
模型调用总Token消耗 1分钟内 > 10,000
模型首Token平均耗时 1分钟内 > 10秒
...
```

自定义模板支持最多 10 个条件参数，条件组合支持 AND/OR，统计周期 1~10080 分钟。每条规则最多关联 50 个模型。

也可在监控详情页点击指标图表上的**告警铃铛**快速为当前模型/指标配置告警。

### 3. 查看与投递日志

**审计日志**默认开启，保留 30 天，记录 Request ID、时间、模型、Token 用量、延迟、状态等，不含 Prompt/Response。支持按时间、模型、API Key、状态码、Request ID 筛选。

**推理日志**需手动开启，额外记录完整 Prompt/Response，单条上限 128K（超出截断，完整内容需到 SLS 查看）。开启前提：先完成审计日志投递配置。

**自定义业务标识**：调用时通过请求头 `X-DashScope-Custom-Data` 传入业务 ID，写入审计日志 `extras.custom_data` 字段（前 512 字符），用于关联业务请求与模型调用：

```python
response = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}],
    extra_headers={"X-DashScope-Custom-Data": "order-20261028-001"},
)
```

### 4. 监控数据投递

在监控概览页开启投递，将指标数据自动写入云监控 Prometheus 实例（仅支持云监控实例，不支持自建 Prometheus）。存量已开启高级监控的用户默认开启投递。

## 限制与注意事项

- **地域限制**：美国（弗吉尼亚）不支持查看模型用量；推理日志仅北京和新加坡地域支持。
- **费用影响**：开启监控数据投递产生云监控费用；开启日志投递产生 SLS 费用；告警规则本身免费。
- **数据不可补录**：关闭日志投递期间产生的日志不会同步到 SLS，且无法补录。
- **SLS 日志库**：不要修改索引或删除百炼创建的日志库，否则导致查询/投递失败。
- **自定义请求头**：仅 OpenAI 兼容 Chat 接口和百炼原生 API 支持，Responses 接口与 Anthropic Messages 接口暂不支持；值建议使用 ASCII 字符，勿传入敏感信息。
- **免费额度用完即停**：开启后额度耗尽返回 403（`AllocationQuota.FreeTierOnly`）；开启后需额度完全消耗才能关闭。

> **注意**：失败次数、失败率、限流错误次数和内容安全拦截次数已从模型用量详情移至[模型监控](../../raw/model-user-guide/model-monitoring/model-telemetry.md)页面，旧版文档中若仍在用量页描述这些指标属于过时信息。

## 来源文档

- [用量监控](../../raw/model-user-guide/model-monitoring.md) · [官网](https://help.aliyun.com/zh/model-studio/model-monitoring)
- [模型用量](../../raw/model-user-guide/model-monitoring/model-usage-statistics.md) · [官网](https://help.aliyun.com/zh/model-studio/model-usage-statistics)
- [模型告警](../../raw/model-user-guide/model-monitoring/model-alert.md) · [官网](https://help.aliyun.com/zh/model-studio/model-alert)
- [模型监控](../../raw/model-user-guide/model-monitoring/model-telemetry.md) · [官网](https://help.aliyun.com/zh/model-studio/model-telemetry)
- [模型日志](../../raw/model-user-guide/model-monitoring/model-log.md) · [官网](https://help.aliyun.com/zh/model-studio/model-log)



