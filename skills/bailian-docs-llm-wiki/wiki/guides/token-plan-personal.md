# token plan personal

[Token](../concepts/token.md) Plan 个人版是面向开发者的一站式模型调用与智能体开发套餐，提供按月订阅的 Credits 额度、模型调用能力及可选的 Harness 权益（Standard/Pro 档位专属）。其核心设计分离了模型调用（通过 `sk-sp-xxx` [Token](../concepts/token.md) Plan 专属 API Key，按 Credits 抵扣）与 AgentStudio 工具调用（通过 `sk-xxx` 百炼通用 API Key，走 Harness 权益独立计量），确保资源边界清晰、计费透明。所有权益均绑定华北2（北京）地域，不支持跨地域使用。

## 支持的模型与功能

- **模型范围**：覆盖千问（`qwen4-max`, `qwen3.8-flash` 等）、万相（`wan2.7-image`, `wan3.0-video`）、DeepSeek（`deepseek-v4.1-flash`）、智谱 AI（`glm-5.3`）、HappyHorse（`happyhorse-1.1-t2v`）及领域模型（如 `decision-model-preview` 限时免费）。详见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) 中“支持的模型”章节。
- **内置工具（模型侧）**：`web_search`, `web_search_image`, `image_search`, `web_extractor`, `code_interpreter` 等能力内嵌于模型 Responses API 调用中，**按 Credits 抵扣**，无需额外配置，与 Harness 权益无关。
- **Harness 工具（AgentStudio 侧）**：联网搜索增强版、垂类搜索、网页解析、图像生成、语音合成、语音识别、代码解释器等，仅 Standard/Pro 套餐附赠，**不占用 Credits**，详见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

> **注意**：文档 2 中“支持的模型内置工具”表格列出的 `web_search` 等工具，属于模型原生能力，调用时消耗 Credits；而文档 1 中“Harness 权益”所列的“联网搜索增强版”“垂类搜索”等是独立服务，调用时消耗 Harness 额度。二者名称相似但归属不同体系、计费路径完全隔离，开发者需严格区分使用场景与凭证类型。

## 关键参数

- **API Key 类型**：
  - 模型调用：必须使用 `sk-sp-xxx` 格式的 [Token](../concepts/token.md) Plan 专属 API Key，否则无法抵扣 Credits；
  - Harness 工具调用：必须使用 `sk-xxx` 格式的百炼通用 API Key（非 `sk-sp-xxx`），系统据此自动识别并应用 Harness 权益 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。
- **模型参数兼容性**：`auto` 模型不支持 `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）和 `thinking_budget`（OpenAI 兼容）参数 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。
- **地域约束**：所有调用必须指定 `region: cn-beijing`，其他地域不生效。

## 使用方式

1. **模型调用**：
   - 使用 `sk-sp-xxx` Key，调用 `/v1/chat/completions` 或 `/v1/models/{model_id}/infer` 等标准模型接口；
   - 内置工具（如 `web_search`）通过 `tool_choice` 或 `tools` 字段在请求中声明，自动触发并计入 Credits 消耗。

2. **Harness 工具调用**：
   - 在控制台 [我的订阅 > Harness 权益](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal) 页签确认可用工具及剩余额度；
   - 获取 `sk-xxx` 百炼 API Key；
   - 通过 MCP 协议接入（推荐）或直接 HTTP 调用各工具的 MCP Endpoint（如 `https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp`），并在请求头中携带 `Authorization: Bearer YOUR_API_KEY` [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)；
   - CLI/SDK 接入示例（如 `opencode mcp add`、`claude mcp add`）见原始文档对应章节。

## 限制和注意事项

- **档位限制**：Harness 权益仅 Standard 与 Pro 套餐包含；Lite 与 Essential 套餐**不提供任何 Harness 免费额度或折扣**，且团队版不支持该权益。
- **额度规则**：
  - 每月免费额度按订阅周期发放，**不结转**；
  - 升配时剩余额度按公式折算（`剩余 = (原总−已用) + (新总−原总)×剩余天数÷30`，向上取整），具体以控制台为准 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。
- **凭证隔离**：`sk-sp-xxx` 与 `sk-xxx` **不可混用**——前者调用模型（Credits），后者调用 Harness 工具（权益/折扣），混用将导致调用失败或计费错误。
- **地域与退订**：仅支持华北2（北京）；个人版**不支持自助退订或降配**，到期后 API Key 失效，续购后自动恢复。
- **用量包无效范围**：用量包（100元/20,000 Credits）**仅补充模型 Credits**，对 Harness 服务的超额调用无任何抵扣作用 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

## 来源文档

- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)
- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)


