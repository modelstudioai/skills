# token plan guide

Token Plan 是阿里云百炼推出的 AI 模型订阅服务，采用 Credits 统一计量体系，支持在兼容的编程与智能体工具中交互式使用。该服务分为个人版和团队版，通过专属 API Key（`sk-sp-`）接入，额度按订阅月重置且不结转，旨在为开发者提供稳定、可控的模型调用体验。

## 支持的模型与功能

Token Plan 支持多种主流大语言模型及多模态能力，具体支持列表因版本而异：
*   **个人版**：主要支持千问、万相、DeepSeek、智谱 AI、HappyHorse 等系列模型。
*   **团队版**：除上述模型外，还额外支持月之暗面、MiniMax 等模型系列。

除了文本对话，Token Plan 还支持通过扩展机制接入图像生成、视频生成、语音合成/识别等多模态模型。此外，个人版 Standard 及以上套餐附赠 Harness 权益，可调用 AgentStudio 工具（如联网搜索、代码解释器等），这部分消耗独立于 Credits 之外。详细的支持模型列表及差异对比，请参考 [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md)。

## 关键参数与计费规则

### Credits 计量单位
Credits 是 Token Plan 的统一计量单位，不等于 Token。单次请求消耗的 Credits 由输入 Token、缓存 Token 和输出 Token 共同决定，且不同模型的单价不同。影响消耗的主要因素包括：
*   **上下文长度**：历史消息越长，输入 Token 越多。
*   **思考模式**：开启思考会增加输出 Token 消耗。
*   **工具调用**：通过模型接口触发的内置工具或 MCP 调用会增加消耗；但通过 `sk-` 调用的 Harness 权益工具不消耗 Credits。
*   **缓存命中**：缓存命中的 Token 单价通常低于正常输入 Token。

### 抵扣顺序与额度重置
1.  **优先抵扣**：当前订阅月的套餐额度（团队版为坐席月度额度）。
2.  **次级抵扣**：套餐用尽后，自动抵扣用量包（个人版）或共享用量包（团队版，优先抵扣最近到期的包）。
3.  **阻断机制**：所有可用额度用尽后，消耗 Credits 的调用将被阻断，**不会**自动转为按量计费。

额度按订阅月自动重置，未用完的额度**不结转**至下一周期。升级套餐时，新增额度按剩余时间折算，已用 Credits 不清零。具体的计算公式和示例见 [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)。

> **注意**：阿里云百炼通用 API Key（`sk-`）仅用于抵扣个人版附赠的 Harness 权益额度，**不能**用于抵扣模型调用额度。若误用通用 Key 进行模型调用，将产生独立的按量计费费用，无法通过 Credits 事后抵扣。

## 使用方式

### 快速接入
Token Plan 兼容 OpenAI 和 Anthropic 协议，支持 Claude Code、Codex、Qwen Code、OpenClaw 等主流开发工具。接入时需使用以 `sk-sp-` 开头的专属 API Key 和对应的 Base URL。

以 Claude Code 为例，可通过以下命令完成配置：
```bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent claude-code --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

### 思考模式控制
部分混合思考模型（如 qwen4-max, qwen3.8-max 等）支持通过 API 参数控制推理力度：
*   `enable_thinking`：开启或关闭思考。
*   `reasoning_effort`：调整推理等级（minimal/low/medium/high/xhigh/none）。
*   `thinking_budget`：限制思考长度（范围 1–262144）。

> **注意**：qwen4-max 不能同时设置 `reasoning_effort` 和 `thinking_budget`。`auto` 模型不支持直接设置思考预算，需固定到具体推理模型后再配置。

## 限制和注意事项

### 使用范围限制
Token Plan **仅限在编程工具和智能体工具中交互式使用**。严禁用于自动化脚本、自定义应用程序后端或非交互式批量调用场景。违规使用可能导致订阅暂停或 API Key 封禁。相关规范详见 [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md)。

### 并发与限流
*   **个人版**：并发能力与档位相关（Lite: 1-2, Essential: 2-3, Standard: 3-4, Pro: 6-8 个 Agent）。高峰期可能出现排队等待。
*   **团队版**：基于多租户隔离架构，高峰期间不排队，但仍存在动态调整的并发上限。
*   **限流阈值**：TPM/RPM 限流额度不支持提升。遇到 `429 Requests rate limit exceeded` 时，应精简上下文、降低请求频率或减少并发数。

### 数据隐私
*   **个人版**：使用期间，模型输入及生成内容将用于服务改进与模型优化。
*   **团队版**：**不会**使用对话数据训练模型。

### 常见报错排查
| 现象 | 原因 | 处理方式 |
| :--- | :--- | :--- |
| `429 insufficient_quota` | 额度用尽 | 等待重置、升级或购买用量包 |
| `401 InvalidApiKey` | Key 错误或过期 | 确认使用 `sk-sp-` 开头的 Key 且无空格 |
| `404 model_not_found` | 模型 ID 错误 | 检查模型名称大小写及是否在支持列表中 |
| `403 AccessDenied` | 权限不足 | 确认模型是否支持当前版本（个人/团队） |

## 来源文档

- [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-guide)
- [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-usage-quota)
- [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-overview)
- [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-faq)
- [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-permissions-and-usage)


