# coding plan guide

Coding Plan 是阿里云百炼提供的固定月费编程订阅服务，整合千问、GLM、Kimi、MiniMax 等模型，兼容主流 AI 编程工具。通过专用 API Key 和 Base URL 接入 Claude Code、OpenCode、Qwen Code 等工具，以请求次数计量额度，成本可控且无欠费风险。本文汇总套餐规格、接入方式、关键参数与常见限制，供开发者快速上手。

## 支持的模型与功能

当前仅提供 **Pro 高级套餐**（¥200/月），支持以下精确版本模型：

| 模型 | 图片理解 | 最大思维链长度 |
|------|---------|--------------|
| qwen3.7-plus | ✅ | 262,144 |
| qwen3.6-plus | ✅ | 81,920 |
| kimi-k2.5 | ✅ | 81,920 |
| glm-5 | ❌ | 32,768 |
| MiniMax-M2.5 | ❌ | 默认启用，无需配置 |
| qwen3.5-plus | ✅ | 81,920 |

> **注意**：Lite 套餐已于 2026 年 3 月 20 日停止新购，4 月 13 日停止续费与升级。已购用户可用至到期，后续需迁移至 Pro 套餐。详见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。

所有支持思考模式的模型均可在工具中开启深度推理，具体配置方式因工具而异（见下文"使用方式"）。

## 关键参数

### 用量限制（Pro 套餐）

- **每 5 小时**：6,000 次请求（滚动恢复，每分钟释放 5 小时前的额度）
- **每周**：45,000 次请求（周一 00:00 UTC+8 重置）
- **每月**：90,000 次请求（订阅日对应日 00:00 UTC+8 重置）

单次提问按实际模型调用次数扣额度：简单任务约 5–10 次，复杂任务约 10–30+ 次。

### API Key 与 Base URL

| 项目 | Coding Plan 专用值 |
|------|-------------------|
| API Key 格式 | `sk-sp-xxxxx` |
| OpenAI 兼容端点 | `https://coding.dashscope.aliyuncs.com/v1` |
| Anthropic 兼容端点 | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |

> **注意**：Coding Plan 的 API Key（`sk-sp-`）和 Base URL（`coding.dashscope.aliyuncs.com`）与百炼按量计费的通用 Key（`sk-`）和 URL（`dashscope.aliyuncs.com`）**不互通**。混用会导致额外扣费或鉴权失败。详见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) 中的报错排查表。

## 使用方式

### 1. 订阅与获取凭证

访问 [Coding Plan 购买页](https://common-buy.aliyun.com/coding-plan) 完成订阅。RAM 子账号需主账号在权限管理中添加用户并授予管理员权限后方可订阅。订阅后在控制台 Coding Plan 页面获取专用 API Key。

### 2. 接入 AI 工具

根据工具协议选择对应 Base URL：

- **Anthropic 协议工具**（Claude Code、OpenClaw 等）→ 使用 `/apps/anthropic` 端点
- **OpenAI 协议工具**（OpenCode、Qwen Code、Cline、Codex 等）→ 使用 `/v1` 端点

支持的工具包括：Claude Code、OpenCode、Qwen Code、OpenClaw、Hermes Agent、Grok Build、Codex、Cline、Qoder、Kilo CLI、Cherry Studio、Chatbox、WorkBuddy 等。完整列表参见 [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) 入口页。

### 3. 开启思考模式

各工具配置方式不同：

- **Claude Code**：`/config` → Thinking mode → `true`；`Ctrl+O` 查看思考过程
- **OpenCode**：在 `opencode.json` 中设置 `"thinking": {"type": "enabled", "budgetTokens": <值>}`，值不超过模型上限
- **Qwen Code**：在 `~/.qwen/settings.json` 的 `generationConfig.extra_body` 中设置 `"enable_thinking": true`
- **OpenClaw**：需 v2026.03.02+，TUI 中执行 `/think high`，并在模型配置中添加 `"reasoning": true` 和 `"compat": {"thinkingFormat": "qwen"}`，重启 Gateway 生效

## 限制和注意事项

1. **禁止 API 直接调用**：仅限在交互式编程工具中使用，禁止用于自动化脚本、应用后端或批量调用。违规将导致订阅暂停或 Key 封禁。
2. **不支持退款**：订阅前请确认需求。
3. **数据授权**：使用期间输入和生成内容将用于服务改进与模型优化（服务协议第 5.2 条）。
4. **禁止共享账号**：套餐为订阅人专享，共享可能导致权益受限。
5. **并发与限流**：平台动态分配并发上限，高峰时段可能触发 `concurrency allocated quota exceeded`；短时间高密度请求会触发 `429 usage allocated quota exceeded`，建议拆分大任务分时段提交。
6. **上下文超限**：输入过长会报 `400 InvalidParameter`，可通过新建会话、精简输入或切换长上下文模型解决。OpenCode 用户可配置 `limit` 参数限制上下文长度。
7. **海外可用**：不限使用地域，但需注意网络稳定性，本地代理可能导致流式连接中断。

## 来源文档

- [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-guide)
- [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan)
- [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-faq)


