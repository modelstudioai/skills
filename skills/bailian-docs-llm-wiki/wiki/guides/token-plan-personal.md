# token plan personal

Token Plan 个人版是面向独立开发者的按月订阅服务，提供模型调用 Credits 额度、内置工具能力及 Harness 权益（Standard/Pro 套餐专属），所有权益均绑定百炼账号并限定于华北2（北京）地域。其核心设计兼顾成本可控性与开箱即用的 AI 工具链支持，适用于原型验证、轻量级 Agent 开发及个人项目迭代。详细规则请以控制台实时展示为准。

## 支持的模型/功能

- **支持模型**：覆盖千问（`qwen4-max`、`qwen3.8-flash` 等）、万相（`wan2.7-image`、`wan3.0-video`）、DeepSeek（`deepseek-v4.1-flash` 等）、智谱 AI（`glm-5.3`）、HappyHorse 及领域模型 `decision-model-preview`（[原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)）。  
- **`auto` 模型**：自动路由至最优底层模型，但不支持 `tool_choice`、`thinking.budget_tokens` 和 `thinking_budget` 参数。  
- **内置工具**：通过 Responses API 调用模型时可自动触发 `web_search`、`web_search_image`、`image_search`、`web_extractor`、`code_interpreter`，按 Credits 抵扣，无需单独接入（[原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)）。  
- **Harness 权益**（Standard/Pro 套餐专属）：提供联网搜索增强版、垂类搜索、网页解析、图像生成、语音合成、语音识别、代码解释器等工具的每月免费额度及 88 折后付费，**不占用 Credits**，需使用百炼 API Key（`sk-xxx`）调用 MCP 服务（[原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)）。  
> **注意**：文档 1 中“决策模型 `decision-model-preview` 限时免费”与文档 2 中“Harness 权益不包含 RAG/Memory/Managed Agent 等工具”存在隐含冲突——前者属模型调用（免 Credits），后者属 Harness 工具（享免费额度或折扣），二者计量体系完全隔离，开发者需严格区分调用方式与凭证类型。

## 关键参数

| 参数 | 说明 | 来源 |
|------|------|------|
| `model` | 必填，指定模型 ID（如 `qwen4-max`、`auto`）；`qwen4-max-preview` 已下线，请求自动路由至 `qwen4-max` 并按其计费（[原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)） | 模型调用 |
| `tool_choice` | 仅部分模型支持（`auto` 不支持），用于显式指定工具调用策略 | 模型调用 |
| `thinking.budget_tokens` / `thinking_budget` | Anthropic/OpenAI 兼容参数，`auto` 模型不支持 | 模型调用 |
| MCP `Authorization: Bearer YOUR_API_KEY` | Harness 工具调用必需，必须使用百炼 API Key（`sk-xxx`），**不可用 `sk-sp-xxx`**（[原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)） | Harness 调用 |

## 使用方式

- **模型调用**：使用 Token Plan 专属 API Key（`sk-sp-xxx`），通过 `/v1/chat/completions` 等标准接口发起请求，Credits 自动抵扣。  
- **Harness 工具调用**：  
  1. 在控制台 [我的订阅 > Harness 权益](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan/personal) 查看可用工具及 MCP URL；  
  2. 使用百炼 API Key（`sk-xxx`）配置本地 Agent（如 Qwen Code、Claude Code）的 MCP 客户端；  
  3. 按工具文档配置请求头（`Authorization: Bearer ${DASHSCOPE_API_KEY}`）和 URL（如 `https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp`）。  
- **升级/续费**：支持档位升级（补差价+折算新增 Credits）和周期续费（包月/季/年），但**不重置当期额度**（[原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)）。

## 限制和注意事项

- **地域限制**：仅支持华北2（北京）地域，跨地域调用将失败。  
- **退订与降配**：个人版**不支持退订与降配**；如需更换低档位，须等待当前订阅到期后重新购买。  
- **额度规则**：  
  - 每月 Credits 额度按自然月重置，用尽后可购用量包（100 元/20,000 Credits）补充；  
  - Harness 免费额度按订阅周期发放，**不结转、不退款**；  
  - 用量包**仅补充模型 Credits**，不可用于 Harness 服务（[原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)）。  
- **API Key 隔离**：`sk-sp-xxx`（模型调用/Credits 抵扣）与 `sk-xxx`（Harness 工具/MCP 调用）**不可混用**，错误使用将导致鉴权失败或计费异常。  
- **夜间折扣**：`qwen3.8-*`、`deepseek-v4.*` 等模型在 22:00–08:00 享 4–5 折，具体以控制台实时价格为准。

## 来源文档

- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)
- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)


