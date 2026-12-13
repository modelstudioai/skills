# coding plan guide

Coding Plan 是阿里云百炼提供的固定月费编程订阅套餐，整合千问、GLM、Kimi、MiniMax 等模型，通过专用的 API Key 与 Base URL 接入 Claude Code、OpenCode、Qwen Code、OpenClaw 等主流 AI 编程工具。它与百炼按量计费体系完全隔离，按"模型调用次数"扣减额度，适合在交互式编码场景中控制成本。本页汇总套餐规格、关键配置参数、接入流程与常见报错处理，细节以 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) 与 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) 为准。

## 支持的模型与套餐

当前在售套餐为 **Pro 高级套餐**，¥200/月（新客首月特惠 ¥39.90，以下单页为准）。仅支持下列**精确模型 ID**，区分大小写、前后不得有空格：

| 模型 ID | 说明 |
| --- | --- |
| `qwen3.7-plus` | 推荐，支持图片理解 |
| `qwen3.6-plus` | 推荐，支持图片理解 |
| `kimi-k2.5` | 推荐，支持图片理解 |
| `glm-5` | 推荐 |
| `MiniMax-M2.5` | 推荐，默认启用思考 |
| `qwen3.5-plus` | 更多模型，支持图片理解 |

> **注意**：Lite 基础套餐已于 2026-03-20 00:00（UTC+8）停止新购，2026-04-13 18:00（UTC+8）停止续费与升级；已购用户可用至到期，之后需改订 Pro。此外，"首次续费 5 折"活动已于 2026-04-01 结束，旧文档中的折扣描述已过时。Lite 在停售前支持的模型范围与 Pro 一致。

## 关键参数

### API Key 与 Base URL

- **API Key**：在百炼控制台 Coding Plan 页面获取，格式为 `sk-sp-xxxxx`。
- **Base URL**（按工具所用协议二选一）：
  - OpenAI 兼容：`https://coding.dashscope.aliyuncs.com/v1`
  - Anthropic 兼容：`https://coding.dashscope.aliyuncs.com/apps/anthropic`

> **注意**：套餐 Key/URL 与百炼按量计费的 `sk-xxxxx` + `https://dashscope.aliyuncs.com/...` **不互通**。混用会被识别为按量付费产生额外扣费，或直接报 401/403。Claude Code 必须使用 Anthropic 端点，配成 `/v1` 会报 404。

### 思考模式与 Token 上限

各模型最大思维链长度（OpenCode 中对应 `options.thinking.budgetTokens`）：

| 模型 | 最大 thinking budget |
| --- | --- |
| qwen3.7-plus | 262,144 |
| qwen3.6-plus | 81,920 |
| qwen3.5-plus | 81,920 |
| kimi-k2.5 | 81,920 |
| glm-5 | 32,768 |
| MiniMax-M2.5 | 默认启用，无需配置 |

> **注意**：报错文案 `The thinking_budget parameter must be a positive integer and not greater than 38912` 中的 38912 是随模型上下文动态计算的值，并非固定上限；请以上表及实际报错中的数值为准调整配置。

各工具开启方式：

- **Claude Code**：`/config` → `Thinking mode` 切为 `true`；`Ctrl + O` 查看思考过程。
- **OpenCode**：`options` 中配置 `{"thinking": {"type": "enabled", "budgetTokens": 1024}}`。
- **Qwen Code**：`~/.qwen/settings.json` 的 `modelProviders` 中设置 `generationConfig.extra_body.enable_thinking = true`。
- **OpenClaw**：需 `v2026.03.02` 及以上；TUI 内 `/think high` 选择级别，模型配置中加 `"reasoning": true` 与 `"compat": {"thinkingFormat": "qwen"}`，然后 `openclaw gateway restart`。

其他常用参数：OpenCode 的 `limit.output` 不得超过模型 `max_tokens`，`limit`（上下文）用于避免输入超限；OpenClaw 建议配置 `agents.defaults.models` 限定可用模型，否则会出现未配置模型的调用记录。

## 使用方式

1. **订阅**：访问 Coding Plan 购买页选择套餐。主账号可直接订阅；RAM 子账号需由主账号在百炼「权限管理」中添加用户并授予**管理员**权限后再订阅。名额限量，每日 09:30（UTC+8）补充。
2. **获取凭证**：在控制台 Coding Plan 页面复制 `sk-sp-` 开头的 API Key，并确定所用协议对应的 Base URL。
3. **接入工具**：在 Claude Code、OpenCode、Qwen Code、OpenClaw、Codex、Cline、Qoder、Cherry Studio 等工具中填入 Key 与 Base URL，模型名填写上表中的精确 ID。
4. **开始对话并监控用量**：在控制台 Coding Plan 页面查看额度消耗与订阅状态。

完整步骤见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。

## 额度与限流

Pro 套餐用量限制：每 5 小时 **6,000** 次请求、每周 **45,000** 次、每月 **90,000** 次。

- **计费口径**：一次提问按实际"模型调用次数"扣额度，简单任务约 5–10 次，复杂任务约 10–30+ 次。
- **恢复规则**：
  - 5 小时额度：滚动恢复，每分钟释放 5 小时前的用量（10:00 用 100 次 → 15:00 恢复 100 次）。
  - 周额度：每周一 00:00:00（UTC+8）重置。
  - 月额度：下一个订阅日 00:00:00（UTC+8）重置。
- **并发与突发限流**：并发上限由平台按负载动态调整；短时高频或高 Token 峰值会触发 429，通常等待约一小时恢复，建议拆分大任务、分时段提交。

## 常见报错速查

| 报错 | 原因 | 处理 |
| --- | --- | --- |
| `400 InvalidParameter: Range of input length should be [1, xxx]` | 输入超长 | `/new` 新建会话、精简输入、换长上下文模型；OpenCode 配置 `limit` |
| `401 invalid access token or token expired` | 用了通用 Key／订阅过期／Key 复制不全 | 换 `sk-sp-` Key，确认订阅有效，必要时重置 Key |
| `403 invalid api-key` | 用了通用 Base URL | 改用 `coding.dashscope.aliyuncs.com` 端点 |
| `404 status code (no body)` | Base URL 路径与协议不匹配 | Claude Code 用 `/apps/anthropic` |
| `model 'xxx' is not supported` | 模型不在支持列表或拼写/大小写错误 | 使用精确模型 ID |
| `Connection closed mid-response` | 长连接被网络或本地代理中断 | 客户端会自动重试；排查 VPN/HTTP Proxy |
| `hour/week/month allocated quota exceeded` | 对应周期额度耗尽 | 按上文恢复规则等待 |
| `concurrency / 429 usage allocated quota exceeded` | 并发或突发限流 | 稍后重试、降频、拆分任务 |
| OpenCode `Request Entity Too Large` | 请求体过大 | `/new` 或 `/compact`；升级到 ≥ 1.2.16 |
| Claude Code `Failed to connect to api.anthropic.com` | 首启初始化认证受地域限制 | 在 `~/.claude.json` 顶层加 `"hasCompletedOnboarding": true` 后重启 |
| Claude Code `switched from npm to native installer` | 安装方式变更提示 | 执行 `claude install` 迁移，不影响使用 |

更多排查细节见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

## 限制与注意事项

- **不支持退款**，订阅前请确认需求。
- **严禁 API 调用**：仅限在编程工具中交互式使用，禁止用于自动化脚本、应用后端或非交互式批量调用；违规可能导致订阅暂停或 API Key 封禁。
- **数据使用授权**：使用期间的模型输入与生成内容将用于服务改进与模型优化；停用可终止后续授权，但不追溯已授权数据（服务协议第 5.2 条）。
- **禁止账号共享**：套餐为订阅人专享，共享可能导致权益受限，也易触发 429 限流。
- **地域**：不限制使用地域，海外用户可正常使用；如遇网络延迟需自行排查链路。

> **注意**：[Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) 仅为目录页，只包含"概述"与"常见问题"两个子链接，无实质内容；检索到该页时应直接跳转至上述两篇子文档，避免引用过时入口。

## 来源文档

- [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-guide)
- [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan)
- [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-faq)


