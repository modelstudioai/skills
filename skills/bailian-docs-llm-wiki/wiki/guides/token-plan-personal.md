# token plan personal

Token Plan 个人版是面向独立开发者的按月订阅模型服务计划，提供固定 Credits 额度、可选并发能力及附加的 Harness 工具权益（Standard/Pro 套餐专属）。其核心设计为模型调用与 AgentStudio 工具调用分离计量：模型请求使用 `sk-sp-xxx` 专属 API Key 按 Credits 抵扣；Harness 工具（如联网搜索、图像生成等）则使用标准百炼 API Key（`sk-xxx`）调用 MCP 接口，消耗独立额度且不占用任何 Credits。该计划目前仅支持华北2（北京）地域。

## 支持的模型与功能

- **模型范围**：覆盖千问（`qwen4-max`, `qwen3.8-flash` 等）、万相（`wan2.7-image-pro`, `wan3.0-video`）、DeepSeek（`deepseek-v4.1-flash`）、智谱 AI（`glm-5.3`）、HappyHorse（`happyhorse-1.1-t2v`）及领域模型（`decision-model`）。`qwen4-max-preview` 已下线，请求自动路由至 `qwen4-max` 并按其计费 [原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。
- **内置工具（模型侧）**：通过 Responses API 调用模型时可自动触发 `web_search`, `image_search`, `web_extractor`, `code_interpreter` 等能力，**按 Credits 抵扣**，无需额外配置 [原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。
- **Harness 工具（独立服务侧）**：Standard/Pro 套餐附赠联网搜索增强版、垂类搜索、网页解析、图像生成、语音合成、语音识别、代码解释器等 AgentStudio 工具，**不占用 Credits，独立计量**，详见 [原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

> **注意**：文档 2 中“支持的模型内置工具”表格列出的 `web_search` 等能力，与文档 1 中 Harness 权益下的 `联网搜索增强版` 是**不同服务**：前者是模型原生能力（走 `/v1/chat/completions`，消耗 Credits），后者是独立 MCP 服务（走 `/api/v1/mcps/.../mcp`，消耗 Harness 额度）。开发者需严格区分调用路径与凭证类型。

## 关键参数

| 参数类别 | 说明 |
|---------|------|
| **API Key 类型** | - 模型调用：必须使用 Token Plan 专属 `sk-sp-xxx` Key（仅用于 `/v1/chat/completions` 等模型接口）<br>- Harness 工具：必须使用标准百炼 `sk-xxx` Key（仅用于 `/api/v1/mcps/.../mcp` 等 MCP 接口）<br>两者不可混用，混用将导致鉴权失败或计费错误 [原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) |
| **模型参数兼容性** | `auto` 模型不支持 `tool_choice`, `thinking.budget_tokens`（Anthropic 兼容）和 `thinking_budget`（OpenAI 兼容）参数 [原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) |
| **地域约束** | 全量服务（模型 + Harness）均仅支持华北2（北京）地域，跨地域调用将失败 [原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) |

## 使用方式

1. **模型调用**  
   - 使用 `sk-sp-xxx` Key，调用标准百炼模型 API（如 `https://dashscope.aliyuncs.com/api/v1/chat/completions`）  
   - 在 `messages` 或 `tools` 字段中声明内置工具（如 `web_search`），由模型自动调度  

2. **Harness 工具调用**  
   - 使用 `sk-xxx` Key，通过 MCP 协议接入  
   - 获取各工具 MCP URL：登录控制台 → **我的订阅** → **Harness 权益**页签 → 点击对应工具卡片 → 查看“MCP 地址”  
   - 配置示例（以联网搜索增强版为例）：  
     ```bash
     opencode mcp add EnhancedSearch \
       --url https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp \
       --header "Authorization=Bearer YOUR_SK_XXX_KEY"
     ```  
   - 完整接入流程与多客户端（Codex/Claude Code/Qwen Code）配置详见 [原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)

## 限制和注意事项

- **套餐绑定**：Harness 权益仅 Standard/Pro 套餐附赠；Lite/essential 套餐无此权益，团队版不支持 [原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)  
- **额度规则**：每月免费额度按订阅周期发放，**不结转**；升配后剩余额度按公式折算（`剩余 = (原剩余额度) + (新-原额度) × 剩余天数 ÷ 30`），向上取整 [原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)  
- **计费隔离**：Harness 调用**绝不消耗**套餐 Credits、用量包或模型试用额度；超出免费额度后，按原价 88 折后付费，走独立账单 [原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)  
- **退订与降配**：个人版不支持自助退订；不支持降配，到期后需重新购买低档位 [原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)  
- **模型变更**：`qwen4-max-preview` 已下线，所有调用自动路由至 `qwen4-max`，预览期折扣失效，建议立即更新模型 ID 配置 [原文标题](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)

## 来源文档

- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)
- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)


