# coding plan guide

Coding Plan 是阿里云百炼平台推出的固定月费订阅服务，整合了千问、GLM、Kimi、MiniMax 等主流大模型，专为 AI 编程工具设计。该方案通过独立的 API Key 和 Base URL 实现额度抵扣，旨在帮助开发者控制成本并防范欠费风险。本文档基于 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) 及 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) 整理核心配置与使用规范。

## 支持的模型与套餐详情

目前 Coding Plan 主要提供 **Pro 高级套餐**（¥200/月）。Lite 基础套餐已于 2026 年 3 月停止新购，并于 4 月停止续费，建议新用户直接选择 Pro 套餐。

### 支持模型列表
Pro 套餐仅支持以下精确版本模型，使用时需确保模型 ID 完全匹配：
*   **推荐模型**：`qwen3.7-plus`、`qwen3.6-plus`、`kimi-k2.5`、`glm-5`、`MiniMax-M2.5`
*   **更多模型**：`qwen3.5-plus`

> **注意**：部分模型（如 qwen3.7-plus, kimi-k2.5）支持图片理解功能。若报错 `model 'xxx' is not supported`，请检查模型名称拼写、大小写及是否包含空格，详见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

### 用量限制与恢复机制
*   **每 5 小时**：6,000 次请求。采用滚动恢复机制，每分钟自动释放 5 小时前消耗的额度。
*   **每周**：45,000 次请求。每周一 00:00:00 (UTC+8) 重置。
*   **每月**：90,000 次请求。在下一个月订阅日的 00:00:00 (UTC+8) 重置。

单次提问的额度消耗取决于任务复杂度，简单任务约消耗 5-10 次，复杂任务可能超过 30 次。可在控制台查看实时用量。

## 关键参数配置

正确使用 Coding Plan 的核心在于区分其与百炼通用按量付费服务的凭证差异。**严禁混用** API Key 和 Base URL，否则会导致额外扣费或认证失败。

| 参数项 | Coding Plan 专用值 | 说明 |
| :--- | :--- | :--- |
| **API Key** | `sk-sp-xxxxx` | 格式必须以 `sk-sp-` 开头。在 Coding Plan 页面获取。 |
| **Base URL (OpenAI)** | `https://coding.dashscope.aliyuncs.com/v1` | 适用于兼容 OpenAI 协议的工具。 |
| **Base URL (Anthropic)** | `https://coding.dashscope.aliyuncs.com/apps/anthropic` | 适用于 Claude Code 等 Anthropic 协议工具。 |

> **注意**：若误用百炼通用 API Key (`sk-xxxxx`) 或通用 Base URL (`dashscope.aliyuncs.com`)，系统将识别为按量付费，导致产生额外费用且无法抵扣套餐额度。

## 使用方式与接入步骤

### 1. 订阅与授权
访问 Coding Plan 购买页进行订阅。主账号可直接操作；RAM 子账号需由主账号在“权限管理”中添加用户并授予“管理员”权限后方可订阅。

### 2. 获取凭证
登录 [Coding Plan 页面](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan)，复制专属的 API Key 和对应的 Base URL。

### 3. 接入 AI 编程工具
Coding Plan 兼容多种主流开发工具，包括但不限于：
*   **命令行/终端类**：Claude Code, Qwen Code, Codex, Kilo CLI, OpenClaw
*   **IDE/编辑器插件**：Cline (VS Code), Cursor (Grok Build)
*   **桌面客户端**：Cherry Studio, Chatbox, WorkBuddy
*   **其他**：OpenCode, Hermes Agent, Qoder

具体配置方法请参考各工具的官方文档或百炼平台的 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) 中的快速开始章节。

### 4. 思考模式配置
多数支持深度思考的模型默认开启或可通过配置启用。不同工具的配置方式略有差异：
*   **Claude Code**：输入 `/config` 切换 Thinking mode 为 true。
*   **OpenCode**：在 `opencode.json` 中设置 `"thinking": { "type": "enabled", "budgetTokens": 1024 }`。需注意 `budgetTokens` 不能超过模型上限（如 qwen3.7-plus 最大为 262,144）。
*   **Qwen Code**：在 `settings.json` 的 `generationConfig.extra_body` 中设置 `"enable_thinking": true`。
*   **OpenClaw**：需确认版本 ≥ v2026.03.02，并在配置文件中添加 `"compat": { "thinkingFormat": "qwen" }` 及 `"reasoning": true`。

## 限制与注意事项

### 使用场景限制
*   **仅限交互式编程工具**：Coding Plan 严禁用于自动化脚本、后端服务调用或非交互式批量处理。违规使用可能导致 API Key 被封禁。
*   **账号专享**：套餐权益绑定订阅人，禁止共享账号。

### 数据隐私
使用期间，模型的输入内容及生成结果将用于服务改进与模型优化。停止使用可终止后续授权，但不涵盖已产生的数据。详细条款参见阿里云百炼服务协议。

### 常见故障排查
根据 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)，遇到连接错误时请重点检查：
1.  **401 Invalid Access Token**：确认使用的是 `sk-sp-` 开头的 Key，且未过期。
2.  **403 Invalid API-Key**：确认 Base URL 使用了 `coding.dashscope.aliyuncs.com` 域名。
3.  **Connection Closed Mid-response**：通常由网络波动或本地代理（VPN/HTTP Proxy）干扰长连接导致，建议关闭代理或新建会话重试。
4.  **Quota Exceeded**：触发限流时，等待对应周期（5小时/周/月）额度恢复即可。

## 来源文档

- [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-guide)
- [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan)
- [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-faq)


