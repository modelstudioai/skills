# coding plan guide

Coding Plan 是阿里云百炼提供的固定月费编程订阅服务，整合千问、GLM、Kimi、MiniMax 等模型，兼容主流 AI 编程工具。开发者通过专用 API Key 和 Base URL 接入 Claude Code、OpenCode、Qwen Code 等工具，以可控成本使用多模型能力，避免按量计费的欠费风险。本文汇总套餐规格、接入方式、关键参数与常见限制，供开发者快速上手。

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

> **注意**：Lite 套餐已于 2026 年 3 月 20 日停止新购，4 月 13 日起停止续费与升级。已购用户可用至到期，后续需迁移至 Pro 套餐。详见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。

**核心功能**：
- 多模型切换，支持深度思考模式（thinking mode）
- 兼容 OpenAI 协议与 Anthropic 协议
- 支持 15+ 主流编程工具接入

## 关键参数

### 用量限制（Pro 套餐）

| 维度 | 限额 | 恢复机制 |
|------|------|---------|
| 每 5 小时 | 6,000 次请求 | 滚动恢复，每分钟释放 5 小时前的额度 |
| 每周 | 45,000 次请求 | 每周一 00:00:00 (UTC+8) 重置 |
| 每月 | 90,000 次请求 | 下一订阅日 00:00:00 (UTC+8) 重置 |

单次提问按实际模型调用次数扣额度：简单任务约 5–10 次，复杂任务约 10–30+ 次。

### API Key 与 Base URL

- **API Key 格式**：`sk-sp-xxxxx`（在 [Coding Plan 控制台](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan) 获取）
- **OpenAI 兼容端点**：`https://coding.dashscope.aliyuncs.com/v1`
- **Anthropic 兼容端点**：`https://coding.dashscope.aliyuncs.com/apps/anthropic`

> **注意**：Coding Plan 的 API Key（`sk-sp-`）和 Base URL（`coding.dashscope.aliyuncs.com`）与百炼按量计费的通用 API Key（`sk-`）和 Base URL（`dashscope.aliyuncs.com`）**不互通**。混用会导致额外扣费或认证失败。参见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) 中的报错排查。

### 思考模式配置示例

不同工具开启方式各异：

- **Claude Code**：`/config` → Thinking mode → `true`
- **OpenCode**：配置 `options.thinking.budgetTokens`（不超过模型上限）
- **Qwen Code**：`settings.json` 中设置 `"enable_thinking": true`
- **OpenClaw**：`/think high` + 配置 `"reasoning": true` 和 `"compat": {"thinkingFormat": "qwen"}`

## 使用方式

### 1. 订阅套餐

访问 [Coding Plan 购买页](https://common-buy.aliyun.com/coding-plan) 选购 Pro 套餐。RAM 子账号需主账号在权限管理中添加并授予管理员权限后方可订阅。

### 2. 获取凭证

在控制台获取专用 API Key，根据所用工具选择对应协议的 Base URL。

### 3. 接入编程工具

支持的工具包括：Claude Code、OpenCode、Qwen Code、OpenClaw、Hermes Agent、Grok Build、Codex、Cline、Cherry Studio、Chatbox、Qoder、Kilo CLI、WorkBuddy 等。各工具配置方法参见对应文档。

### 4. 开始使用

配置完成后在工具中发起对话即可，额度消耗可在控制台实时查看。

## 限制和注意事项

1. **禁止 API 直接调用**：仅限在编程工具中交互式使用，禁止用于自动化脚本、应用后端或批量调用。违规将导致订阅暂停或 Key 封禁。
2. **不支持退款**：订阅前请确认需求。
3. **账号专享**：禁止共享，共享可能导致权益受限。
4. **数据授权**：使用期间模型输入输出将用于服务改进与模型优化（详见服务协议第 5.2 条）。
5. **并发限流**：平台动态分配并发上限，高峰时段可能触发 `concurrency allocated quota exceeded`，等待片刻重试即可。
6. **海外可用**：不限使用地域，但需确保网络可稳定访问 `coding.dashscope.aliyuncs.com`。

> **注意**：[Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) 页面仅为目录索引，实际内容已迁移至子页面。如遇文档链接指向旧版路径，请以最新子页面为准。

### 常见报错速查

| 报错 | 原因 | 解决 |
|------|------|------|
| `401 invalid access token` | 误用通用 Key / 订阅过期 / Key 不完整 | 使用 `sk-sp-` Key，确认订阅状态 |
| `403 invalid api-key` | 误用通用 Base URL | 改用 `coding.dashscope.aliyuncs.com` 端点 |
| `model 'xxx' is not supported` | 模型名拼写错误或不在支持列表 | 核对精确模型 ID，区分大小写 |
| `hour/week/month allocated quota exceeded` | 对应周期额度耗尽 | 等待自动恢复 |
| `429 usage allocated quota exceeded` | 短时请求过密或 Token 峰值过高 | 降低频率，拆分大任务 |

## 来源文档

- [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan)
- [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-guide)
- [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-faq)



