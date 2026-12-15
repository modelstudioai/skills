# token plan personal

Token Plan 个人版是阿里云百炼面向个人开发者提供的订阅服务，支持通过 Credits 额度调用多种大模型及内置工具。该套餐目前仅支持华北2（北京）地域，分为 Lite、Essential、Standard 和 Pro 四个档位，不同档位对应不同的月度额度、并发限制及附加权益。

## 支持的模型与功能

个人版套餐覆盖文本生成、视觉理解、图片/视频生成、语音交互等多种能力。具体支持的模型 ID 包括：

*   **千问系列**：`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen-image-3.0-pro`、`qwen-audio-3.0-tts-plus` 等。
*   **万相系列**：`wan2.7-image`、`wan3.0-video` 等。
*   **第三方模型**：DeepSeek (`deepseek-v4-pro`, `deepseek-v4-flash`)、智谱 AI (`glm-5.4`, `glm-5.3`)、HappyHorse/HappyWan (视频生成)。
*   **领域模型**：`decision-model`。

> **注意**：原 `qwen4-max-preview` 已下线，请求将自动路由至 `qwen4-max` 并按标准价格计费，建议更新配置中的模型 ID。此外，`auto` 模型不支持 `tool_choice` 及部分 thinking 相关参数。详见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。

### 内置工具
通过 Responses API 调用时，以下工具会自动触发并抵扣 Credits，无需单独接入：
*   联网搜索 (`web_search`)
*   文搜图 (`web_search_image`)
*   图搜图 (`image_search`)
*   网页抓取 (`web_extractor`)
*   代码解释器 (`code_interpreter`)

## 关键参数与定价

套餐按订阅月计算额度，主要参数如下表所示：

| 档位 | 定价 (元/月) | 每月限额 (Credits) | 并发 Agent | 核心权益 |
| :--- | :--- | :--- | :--- | :--- |
| **Lite** | 39 (新用户限时 19.5) | 20,000 | 1-2 个 | 基础模型与工具 |
| **Essential** | 79 (新用户限时 39.5) | 45,000 | 2-3 个 | Lite 全部权益 |
| **Standard** | 139 | 80,000 | 3-4 个 | Essential 全部权益 + Harness 权益 |
| **Pro** | 312 | 200,000 | 6-8 个 | Standard 全部权益 + 更高并发 + Harness 权益 |

*   **用量包**：可额外购买，100 元/个/月，包含 20,000 Credits，有效期 1 个月，不占用套餐月额度，最多持有 5 个。
*   **夜间折扣**：每晚 22:00 - 次日 08:00，调用 `qwen3.8-max/flash` 享 4 折，部分 DeepSeek 模型享 5 折。

详细定价及额度调整规则见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。

## Harness 权益使用方式

Standard 和 Pro 套餐附赠 Harness 权益，涵盖 AgentStudio 工具（如联网搜索增强版、图像生成、知识库 RAG 等）。

### 核心特性
*   **独立计量**：Harness 权益消耗不从套餐 Credits 或用量包抵扣。
*   **免费额度 + 折扣**：每月提供一定次数的免费额度，用尽后超出部分按目录价 88 折计费。
*   **API Key 区分**：
    *   **模型调用**：使用 Token Plan 专属 API Key (`sk-sp-xxx`)，抵扣 Credits。
    *   **Harness 工具**：使用百炼通用 API Key (`sk-xxx`)，通过 MCP 协议调用，享受 Harness 权益。两者不可混用。

### 接入示例
以“联网搜索增强版”为例，需在本地 Agent（如 Claude Code, Qwen Code）中配置 MCP 服务器。URL 为 `https://dashscope.aliyuncs.com/api/v/mcps/EnhancedSearch/mcp`，类型 HTTP Streamable，Header 携带 `Authorization: Bearer YOUR_API_KEY`。

具体各工具的免费额度数值及接入配置指令，请参考 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

## 限制和注意事项

1.  **地域限制**：Token Plan 个人版目前仅支持**华北2（北京）**地域。
2.  **退订与降配**：个人版暂不支持自助退订，也不支持直接降配。如需更换更低档位，需等待当前订阅到期后重新购买。
3.  **升级规则**：支持从低档位升级到高档位。升级不重置当前周期，已用 Credits 不清零，新增额度按剩余时间折算发放。
4.  **额度过期**：套餐月额度和用量包额度均按月计算，未用完的额度在周期结束后作废，不结转至下月。
5.  **账号关联**：新用户限时价仅限同一用户下所有账号均未购买过 Token Plan 个人版时享受。

## 来源文档

- [个人版](../../raw/token-plan-user-guide/token-plan-personal.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal)
- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal-overview)
- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-harness-benefits)


