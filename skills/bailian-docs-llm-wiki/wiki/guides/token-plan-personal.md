# token plan personal

[Token](../concepts/token.md) Plan 个人版是面向独立开发者的按月订阅服务，提供模型调用 Credits 额度、内置工具权益及 Harness 专属能力。所有权益绑定百炼账号，仅限华北2（北京）地域使用，API 调用需配合对应类型的 API Key（`sk-sp-xxx` 用于模型，`sk-xxx` 用于 Harness 工具）。详细规则请参阅 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) 和 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

## 支持的模型/功能

- **模型支持**：覆盖千问（`qwen4-max`、`qwen3.8-flash` 等）、万相（`wan2.7-image-pro`、`wan3.0-video`）、DeepSeek（`deepseek-v4.1-flash-1017`）、智谱 AI（`glm-5.3`）、HappyHorse（`happyhorse-1.1-t2v`）及领域模型（如 `decision-model-preview`，当前限时免费）。`auto` 模型不支持 `tool_choice`、`thinking.budget_tokens` 和 `thinking_budget` 参数。  
- **内置工具**：所有支持模型均可通过 Responses API 自动触发联网搜索（`web_search`）、文搜图（`web_search_image`）、图搜图（`image_search`）、网页抓取（`web_extractor`）、代码解释器（`code_interpreter`），按 Credits 抵扣，无需额外接入。详见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) 中“支持的模型内置工具”章节。  
- **Harness 权益**：Standard 与 Pro 套餐额外附赠独立计量的 Harness 权益，覆盖联网搜索增强版、垂类搜索、网页解析、图像生成、语音合成、语音识别、代码解释器等工具，**不占用任何 Credits**，且享每月免费额度 + 超额 88 折后付费。Lite 与 Essential 套餐不包含该权益。具体工具列表与额度见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

> **注意**：文档 1 中提及 `qwen4-max-preview` 已下线并自动路由至 `qwen4-max`，但文档 2 未涉及此模型变更；开发者应以文档 1 的说明为准，及时更新配置中的模型 ID，避免因预览期折扣失效导致费用异常。

## 关键参数

| 参数 | 说明 | 备注 |
|------|------|------|
| `model` | 必填，指定模型 ID（如 `qwen4-max`、`auto`） | `auto` 不支持 Anthropic/OpenAI 兼容的思考预算参数 |
| `tool_choice` | 仅部分模型支持（`auto` 不支持） | 若需强制启用特定工具，请显式传入 `{"type": "function", "function": {"name": "web_search"}}` |
| API Key 类型 | 模型调用必须使用 [Token](../concepts/token.md) Plan 专属 Key（`sk-sp-xxx`）；Harness 工具调用必须使用百炼通用 Key（`sk-xxx`） | 两者不可混用，[Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) 明确强调此隔离机制 |

## 使用方式

- **模型调用**：使用 `sk-sp-xxx` Key，通过标准 `/v1/chat/completions` 或 `/v1/models/{model}/infer` 接口发起请求，Credits 自动按模型定价抵扣。  
- **Harness 工具调用**：使用 `sk-xxx` Key，通过 MCP 协议直连各工具的 HTTP Streamable 服务端点（如 `https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp`），需在本地 Agent 配置中设置 `Authorization: Bearer YOUR_API_KEY`。接入流程详见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) 中“接入 Harness 工具”章节。  
- **额度管理**：剩余额度、重置时间及消耗明细均在控制台 [我的订阅](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan) 页面查看；Harness 权益需切换至“Harness 权益”页签单独查看。

## 限制和注意事项

- **地域限制**：[Token](../concepts/token.md) Plan 个人版**仅支持华北2（北京）地域**，跨地域调用将失败。  
- **退订与降配**：个人版**不支持退订或降配**；如需更换低档位，须等待当前订阅到期后重新购买。  
- **额度规则**：  
  - 月度 Credits 额度按订阅周期发放，用尽后可购买用量包（100 元/20,000 Credits）补充，但用量包**不适用于 Harness 服务**；  
  - Harness 免费额度按月发放，**不结转、不共享、不抵扣 Credits**，超出后按原价 88 折计费；  
  - 升级套餐时，Credits 补差按剩余天数折算，Harness 权益剩余额度按公式 `（原档位总次数 − 已用次数）+（新档位总次数 − 原档位总次数）× 剩余天数 ÷ 30` 计算（向上取整）。  
- **Key 隔离**：`sk-sp-xxx` 仅用于模型调用（抵扣 Credits），`sk-xxx` 仅用于 Harness 工具调用（抵扣独立权益），混用将导致鉴权失败或计费错误。

## 来源文档

- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)
- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)


