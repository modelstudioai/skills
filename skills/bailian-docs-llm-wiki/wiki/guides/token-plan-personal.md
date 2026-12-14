# token plan personal

Token Plan 个人版是阿里云百炼面向个人开发者提供的订阅服务，支持通过 Credits 额度调用千问、DeepSeek 等主流大模型及内置工具。该套餐分为 Lite、Essential、Standard 和 Pro 四档，其中 Standard 及以上档位额外附赠 Harness 权益，覆盖联网搜索、图像生成等 AgentStudio 工具的免费额度与折扣。目前仅支持华北2（北京）地域。

## 支持的模型与功能

Token Plan 个人版支持多种模态的模型调用，包括文本生成、视觉理解、图片/视频生成及语音交互。具体模型列表如下：

*   **千问系列**：`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen-image-3.0-pro`、`qwen-audio-3.0-tts-plus` 等。
*   **万相系列**：`wan2.7-image`、`wan3.0-video` 等。
*   **第三方模型**：`deepseek-v4.1-flash`、`glm-5.4` 等。
*   **领域模型**：`decision-model`（接入方法参见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)）。

> **注意**：原 `qwen4-max-preview` 已下线，请求将自动路由至 `qwen4-max`，且不再享受预览期折扣，建议更新配置中的模型 ID。此外，`auto` 模型不支持 `tool_choice` 及部分 thinking 预算参数。

除了基础模型调用，所有套餐均支持通过 Responses API 触发内置工具，如 `web_search`（联网搜索）、`code_interpreter`（代码解释器）等，这些操作按 Credits 抵扣，无需单独接入。

## 关键参数与定价

套餐根据每月 Credits 限额、并发 Agent 数量及附加权益进行分级。详细定价与权益对比见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。

| 套餐档位 | 月定价 (元) | 每月限额 (Credits) | 并发 Agent | 核心权益 |
| :--- | :--- | :--- | :--- | :--- |
| **Lite** | 39 | 20,000 | 1-2 | 基础模型与工具 |
| **Essential** | 79 | 45,000 | 2-3 | Lite 全部权益 |
| **Standard** | 139 | 80,000 | 3-4 | Essential 全部权益 + **Harness 权益** |
| **Pro** | 312 | 200,000 | 6-8 | Standard 全部权益 + 更高并发 + **Harness 权益** |

*   **用量包**：可购买补充额度，单价 100 元/个/月（含 20,000 Credits），最多持有 5 个，有效期 1 个月，不占用套餐月额度。
*   **夜间折扣**：每晚 22:00 - 次日 08:00，调用指定模型（如 `qwen3.8-max`、`deepseek-v4-pro` 等）享 4-5 折优惠。

## Harness 权益详解

Standard 和 Pro 套餐附赠 Harness 权益，主要包含 AgentStudio 工具的每月免费额度及后付费 88 折。**Harness 权益独立计量，不消耗 Token Plan 的 Credits**。

### 权益内容
*   **免费额度**：涵盖联网搜索增强版、网页解析、图像生成、语音合成等工具。例如，Pro 套餐每月提供 500 次联网搜索增强版额度。
*   **API Key 区分**：
    *   **模型调用**：使用 Token Plan 专属 API Key（格式 `sk-sp-xxx`），消耗 Credits。
    *   **Harness 工具调用**：使用百炼标准 API Key（格式 `sk-xxx`），消耗 Harness 权益额度或走按量账单。两者不可混用。

### 接入方式
用户可通过 MCP 协议在本地 AI 编程工具（如 Claude Code、Qwen Code、OpenCode）中接入 Harness 工具。以“联网搜索增强版”为例，需配置 HTTP Streamable 类型的 MCP 服务器，URL 为 `https://dashscope.aliyuncs.com/api/v/mcps/EnhancedSearch/mcp`，并在 Header 中携带百炼 API Key。具体配置指令可在控制台“我的订阅 > Harness 权益”页签获取，详见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

## 使用限制与注意事项

1.  **地域限制**：Token Plan 个人版目前仅支持**华北2（北京）**地域。
2.  **退订政策**：个人版暂不支持自助退订。若需更换更低档位，需在当前订阅到期后重新购买。
3.  **升级规则**：支持从低档位向高档位升级。升级不重置当前订阅周期，已用 Credits 不清零，新增额度按剩余时间折算发放。
4.  **额度调整**：自 2026 年 11 月 9 日起，各档位额度上调，Pro 套餐价格下调。存量用户在当前周期内按新额度补齐，新价格于下一周期生效。
5.  **账号关联**：新用户限时价仅限同一用户下所有账号均未购买过 Token Plan 个人版时享受。

## 来源文档

- [个人版](../../raw/token-plan-user-guide/token-plan-personal.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal)
- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal-overview)
- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-harness-benefits)


