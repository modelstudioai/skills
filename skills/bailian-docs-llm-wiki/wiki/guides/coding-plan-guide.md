# coding plan guide

Coding Plan 是阿里云百炼平台推出的固定月费订阅服务，整合了千问、GLM、Kimi、MiniMax 等主流大模型，专为 AI 编程工具设计。通过该计划，开发者可在兼容 OpenAI 或 Anthropic 协议的客户端中享受成本可控的编码辅助体验，同时有效规避按量计费带来的欠费风险。

## 支持的模型与套餐详情

目前 Coding Plan 主要提供 **Pro 高级套餐**（¥200/月），Lite 基础套餐已于 2026 年 3 月停止新购并于 4 月停止续费 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。

### Pro 套餐支持模型
仅支持以下精确版本，使用时需严格匹配模型 ID（区分大小写）：
*   **推荐模型**：`qwen3.7-plus`、`qwen3.6-plus`、`kimi-k2.5`、`glm-5`、`MiniMax-M2.5`
*   **更多模型**：`qwen3.5-plus`

> **注意**：部分模型（如 qwen3.7-plus, kimi-k2.5）支持图片理解功能。若报错 `model 'xxx' is not supported`，请检查模型名称拼写及是否使用了不支持的版本 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

### 用量限制与恢复机制
Pro 套餐采用滚动额度制，具体限制如下：
*   **每 5 小时**：6,000 次请求（滚动恢复，每分钟自动释放 5 小时前的额度）。
*   **每周**：45,000 次请求（每周一 00:00 UTC+8 重置）。
*   **每月**：90,000 次请求（订阅日对应日期 00:00 UTC+8 重置）。

单次提问消耗的额度取决于任务复杂度，简单任务约消耗 5-10 次，复杂任务可能超过 30 次 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。

## 关键配置参数

使用 Coding Plan 必须配置专用的 API Key 和 Base URL，**严禁**与百炼通用按量计费的凭证混用，否则会导致额外扣费或认证失败 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。

| 配置项 | 说明 | 示例值 |
| :--- | :--- | :--- |
| **API Key** | 以 `sk-sp-` 开头，需在 Coding Plan 控制台获取 | `sk-sp-xxxxx` |
| **Base URL (OpenAI)** | 适用于大多数兼容 OpenAI 协议的工具 | `https://coding.dashscope.aliyuncs.com/v1` |
| **Base URL (Anthropic)** | 适用于 Claude Code 等 Anthropic 协议工具 | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |

### 思考模式配置
多数支持深度思考的模型默认开启思考模式，但不同工具的配置方式略有差异：
*   **Claude Code**：输入 `/config` 切换 `Thinking mode` 为 `true`。
*   **OpenCode**：在 `opencode.json` 中设置 `options.thinking.budgetTokens`，需注意各模型的最大思维链长度限制（如 `qwen3.7-plus` 最高支持 262,144 tokens）[Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。
*   **Qwen Code**：在 `settings.json` 的 `generationConfig.extra_body` 中设置 `"enable_thinking": true`。

## 使用方式与接入工具

Coding Plan 兼容主流 AI 编程工具，接入步骤如下：

1.  **订阅服务**：访问购买页选择 Pro 套餐。RAM 子账号需由主账号授予管理员权限后方可订阅 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。
2.  **获取凭证**：在控制台复制专属 API Key 和 Base URL。
3.  **配置工具**：将上述凭证填入支持的工具中。常见支持工具包括：
    *   **CLI/终端类**：Claude Code, Qwen Code, Codex, Kilo CLI
    *   **IDE/编辑器插件**：Cline (VS Code), Cursor
    *   **独立应用/Agent**：OpenClaw, Hermes Agent, Cherry Studio, Chatbox, WorkBuddy

## 限制与注意事项

在使用 Coding Plan 前，请务必知悉以下核心限制，以避免违规导致封禁：

1.  **严禁非交互式调用**：仅限在编程工具（如 IDE 插件、CLI 助手）中使用。**禁止**用于自动化脚本、后端服务或非交互式批量调用。违规使用可能导致 API Key 被封禁 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。
2.  **数据授权**：使用期间，模型输入及生成内容将用于服务改进与模型优化。停止使用可终止后续授权，但不涵盖已产生的数据。
3.  **账号专享**：套餐为订阅人专享，禁止共享账号。
4.  **退款政策**：Coding Plan 服务**不支持退款**。
5.  **常见报错处理**：
    *   `401 invalid access token`：检查是否误用了通用 API Key (`sk-xxx`) 或订阅是否过期。
    *   `403 invalid api-key`：检查是否误用了通用 Base URL。
    *   `Connection closed mid-response`：通常由网络波动或本地代理不稳定引起，建议关闭 VPN/Proxy 后重试 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

## 来源文档

- [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan)
- [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-faq)
- [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-guide)


