# coding plan guide

Coding Plan 是百炼平台面向 AI 编程场景的固定月费订阅服务，整合千问、GLM、Kimi、MiniMax 等模型，兼容 Claude Code、OpenCode、Qwen Code 等主流编程工具。本文汇总套餐规格、接入配置、额度规则与常见报错处理，帮助开发者快速完成订阅与工具接入。

## 支持的模型与功能

当前仅提供 **Pro 高级套餐**（¥200/月），支持以下精确版本的模型 ID（区分大小写）：

| 模型 | 图片理解 | 最大思维链长度（thinking_budget） |
| --- | --- | --- |
| qwen3.7-plus（推荐） | ✅ | 262,144 |
| qwen3.6-plus（推荐） | ✅ | 81,920 |
| kimi-k2.5（推荐） | ✅ | 81,920 |
| glm-5（推荐） | ❌ | 32,768 |
| MiniMax-M2.5（推荐） | ❌ | 默认启用思考，无需配置 budgetTokens |
| qwen3.5-plus | ✅ | 81,920 |

模型清单见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)，思维链上限见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

> **注意**：[Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) 仅为目录索引页，不含实质内容；Lite 基础套餐已于 2026-03-20 停止新购、2026-04-13 停止续费与升级，已购用户可用至到期。首次续费 5 折活动也已于 2026-04-01 结束，请以最新文档和下单页为准。

主要功能特性：

- **深度思考模式**：多数支持思考的模型默认开启，各工具的开启方式不同（见下文）。
- **多协议兼容**：同时提供 OpenAI 兼容与 Anthropic 兼容端点。
- **不限地域**：海外用户可正常使用。

## 关键参数

### API Key 与 Base URL

| 参数 | 值 |
| --- | --- |
| API Key | `sk-sp-xxxxx`（在控制台 Coding Plan 页面获取） |
| OpenAI 兼容 Base URL | `https://coding.dashscope.aliyuncs.com/v1` |
| Anthropic 兼容 Base URL | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |

> **注意**：Coding Plan 的 API Key / Base URL 与百炼按量计费的 `sk-xxxxx` / `dashscope.aliyuncs.com` **不互通**。混用会导致按量扣费或 401/403 报错。Claude Code 必须使用 Anthropic 端点，配成 `/v1` 会报 404。

### 用量限制（Pro 套餐）

- 每 5 小时：6,000 次请求（滚动恢复，每分钟释放 5 小时前的额度）
- 每周：45,000 次请求（每周一 00:00 UTC+8 重置）
- 每月：90,000 次请求（下一个订阅日 00:00 UTC+8 重置）

单次提问按实际**模型调用次数**扣额度：简单任务约 5–10 次，复杂任务约 10–30+ 次。另有平台动态分配的并发上限与短时限流（429），高峰时段可能触发。

### 思考模式配置示例

- **Claude Code**：`/config` → `Thinking mode` 设为 `true`；`Ctrl + O` 查看思考过程。
- **OpenCode**：`options.thinking` 设为 `{"type": "enabled", "budgetTokens": 1024}`，`budgetTokens` 不得超过上表模型上限。
- **Qwen Code**：在 `~/.qwen/settings.json` 的 `generationConfig.extra_body` 中设置 `"enable_thinking": true`。
- **OpenClaw**（需 v2026.03.02+）：TUI 中执行 `/think high`，并在模型配置中添加 `"reasoning": true` 与 `"compat": {"thinkingFormat": "qwen"}`，然后 `openclaw gateway restart`。

## 使用方式

1. **订阅**：访问 Coding Plan 购买页选购 Pro 套餐。RAM 子账号需先由主账号在权限管理中添加用户并授予管理员权限。新客首月 ¥39.90，名额每日 09:30（UTC+8）补充。
2. **获取凭证**：在控制台 Coding Plan 页面复制 `sk-sp-` 开头的 API Key。
3. **接入工具**：按工具协议选择对应 Base URL 配置。已支持 Claude Code、OpenCode、Qwen Code、OpenClaw、Hermes Agent、Codex、Cline、Qoder、Cherry Studio、Kilo CLI 等，详见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) 中的工具列表。
4. **开始对话**：配置完成后在工具中直接使用，用量可在控制台 Coding Plan 页面查看。

### 常见报错速查

| 报错 | 原因与处理 |
| --- | --- |
| `401 invalid access token` | 误用通用 Key / 订阅过期 / Key 复制不完整；必要时在控制台重置 Key |
| `403 invalid api-key` | 误用通用 Base URL，改用 `coding.dashscope.aliyuncs.com` 端点 |
| `404 status code (no body)` | Base URL 路径与协议不匹配（如 Claude Code 用了 `/v1`） |
| `model 'xxx' is not supported` | 模型 ID 拼写/大小写错误或不在支持列表 |
| `Range of input length should be [1, xxx]` | 输入超限：新建会话、精简上下文，或在 OpenCode 配置 `limit` |
| `hour/week/month allocated quota exceeded` | 对应周期额度耗尽，等待恢复/重置 |
| `concurrency / 429 usage allocated quota exceeded` | 并发或短时限流，稍后重试；大任务拆分提交 |
| `Connection closed mid-response` | 网络/本地代理不稳定中断长连接，排查 VPN/Proxy |

更多排查细节（含 Claude Code 初始化认证失败需在 `~/.claude.json` 添加 `"hasCompletedOnboarding": true`、OpenCode `Request Entity Too Large` 需升级至 1.2.16+ 等）见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

## 限制和注意事项

- **不支持退款**，订阅前请确认需求。
- **严禁 API 直调**：仅限在编程工具中交互式使用，禁止用于自动化脚本、应用后端或非交互式批量调用，违规可能导致订阅暂停或 Key 封禁。
- **数据授权**：使用期间的模型输入与输出将用于服务改进与模型优化；停用可终止后续授权，但不追溯已授权数据（服务协议第 5.2 条）。
- **禁止账号共享**：套餐为订阅人专享，共享可能导致权益受限；频繁触发 429 时也应确认 Key 未被他人使用。
- 模型名称必须使用精确版本 ID，不支持模糊匹配或未列出的模型。

## 来源文档

- [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan)
- [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-faq)
- [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-guide)


