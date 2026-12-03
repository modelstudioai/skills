# token plan personal

Token Plan 个人版是面向独立开发者的按月订阅型模型调用服务，提供固定 Credits 额度、内置工具权益及可选 Harness 权益。所有套餐均限定在华北2（北京）地域使用，API 调用需通过 `sk-sp-xxx` 格式的 Token Plan 专属 API Key 进行鉴权。额度按自然月重置，不结转，支持用量包补充和档位升级。

## 支持的模型与功能

- **支持模型**：覆盖千问（`qwen4-max`、`qwen3.8-flash` 等）、万相（`wan2.7-image-pro`、`wan3.0-video`）、DeepSeek（`deepseek-v4.1-flash-1017`）、智谱 AI（`glm-5.3`）、HappyHorse（`happyhorse-1.1-t2v`）及领域模型（`decision-model`）。`qwen4-max-preview` 已下线，请求自动路由至 `qwen4-max` 并按其计费 [原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。
- **`auto` 模型限制**：不支持 `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）和 `thinking_budget`（OpenAI 兼容）参数。
- **内置工具**：所有支持模型均可直接调用 `web_search`、`web_search_image`、`image_search`、`web_extractor`、`code_interpreter` 等工具，按 Credits 抵扣，无需额外接入 [原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。
- **Harness 权益**：Standard 与 Pro 套餐附赠独立于 Credits 的 Harness 权益，覆盖联网搜索增强版、图像生成、语音合成、代码解释器等 AgentStudio 工具，支持每月免费额度 + 88 折后付费，**不占用任何 Credits** [原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

> **注意**：文档 1 中“决策模型”表格标注 `decision-model-preview` 即将下线，但文档 2 未提及该模型是否纳入 Harness 权益范围；实际调用中 `decision-model-preview` 仍限时免费且不扣 Credits，但其生命周期已明确终止，建议尽快迁移至 `decision-model` 或其他稳定模型。

## 关键参数

| 参数 | 说明 | 备注 |
|------|------|------|
| `model` | 必填，模型 ID（如 `qwen4-max`、`auto`） | `auto` 自动路由，不支持部分高级参数 |
| `tool_choice` | 指定工具调用策略 | `auto` 模型不支持此参数 |
| `thinking_budget` / `thinking.budget_tokens` | Anthropic/OpenAI 兼容推理预算控制 | `auto` 模型不支持 |
| `api_key` | 必须为 `sk-sp-xxx` 格式 Token Plan 专属密钥 | Harness 工具需使用 `sk-xxx` 百炼通用密钥，二者不可混用 |

## 使用方式

- **模型调用**：使用 `sk-sp-xxx` API Key，通过百炼标准 `/v1/chat/completions` 等接口发起请求，Credits 自动抵扣。
- **Harness 工具调用**：使用 `sk-xxx` 百炼通用 API Key，通过 MCP 协议调用各工具的 HTTP Streamable 服务端点（如 `https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp`），消耗独立权益额度 [原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。
- **接入流程**：
  1. 控制台「我的订阅」→「Harness 权益」页签查看可用工具；
  2. 点击工具卡片获取 MCP URL 和配置说明；
  3. 按客户端（Qwen Code / Claude Code / Codex / OpenCode）要求注入 MCP 配置及 `DASHSCOPE_API_KEY` 环境变量。

## 限制和注意事项

- **地域限制**：Token Plan 个人版仅支持华北2（北京）地域，跨地域调用将失败。
- **退订与降配**：个人版不支持退订或降配；如需更换低档位，须等待当前订阅到期后重新购买。
- **额度规则**：
  - 月度 Credits 额度按自然月重置，未用完不结转；
  - 用量包（100 元/个/月，含 20,000 Credits）需在有效订阅下购买，最多持有 5 个，有效期 1 个月，过期作废；
  - Harness 免费额度同样按月发放、不结转，超出后按 88 折后付费。
- **密钥隔离**：
  - `sk-sp-xxx`：仅用于模型调用，抵扣 Credits；
  - `sk-xxx`：仅用于 Harness 工具调用，触发权益额度与折扣；
  > **注意**：混用密钥将导致调用失败或计费异常——例如用 `sk-sp-xxx` 调 Harness 服务会返回 401，用 `sk-xxx` 调模型接口将无法匹配 Token Plan 订阅，按公有云目录价计费。

- **升级处理**：
  - 套餐升级不重置周期，补差价并按剩余天数折算新增 Credits；
  - Harness 权益剩余额度按公式 `（原档位总次数 − 已用次数）+（新档位总次数 − 原档位总次数）× 剩余天数 ÷ 30` 补偿，向上取整。

## 来源文档

- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)
- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)


