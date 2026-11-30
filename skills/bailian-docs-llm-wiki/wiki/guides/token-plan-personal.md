# token plan personal

Token Plan 个人版是面向独立开发者的按月订阅模型服务计划，提供不同档位的 Credits 额度、并发能力及附加权益。其中 Standard 与 Pro 套餐额外包含 Harness 权益，覆盖 AgentStudio 多类工具的免费调用额度与后付费折扣，且与模型 Credits 完全隔离计量。所有权益均通过百炼 API Key（`sk-xxx`）调用 MCP 服务实现，不依赖 Token Plan 专属 API Key（`sk-sp-xxx`）。

## 支持的模型与功能

- **支持的模型**：涵盖千问（`qwen4-max`、`qwen3.8-flash` 等）、万相（`wan2.7-image`、`wan3.0-video`）、DeepSeek（`deepseek-v4.1-flash`）、智谱 AI（`glm-5.3`）、HappyHorse 及领域模型 `decision-model-preview`（限时免费）。详见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) 中“支持的模型”章节。
- **内置工具（模型级）**：`web_search`、`web_search_image`、`image_search`、`web_extractor`、`code_interpreter` 等，通过 Responses API 调用，按 Credits 抵扣，无需单独接入。
- **Harness 工具（权益级）**：联网搜索增强版、垂类搜索、网页解析、图像生成、语音合成、语音识别、代码解释器等 AgentStudio 工具，享有独立免费额度与 88 折后付费，**不占用 Credits**。具体工具列表与额度见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

> **注意**：文档 2 中“支持的模型内置工具”表格所列 `web_search` 等为模型原生能力，按 Credits 计费；而文档 1 中的“联网搜索增强版”等 Harness 工具为独立服务，走 Harness 权益计量。二者名称相似但技术路径、计费体系、API Key 类型均不同，不可混用。

## 关键参数

| 参数 | 说明 | 来源 |
|------|------|------|
| `API Key` | Harness 工具必须使用百炼 API Key（`sk-xxx`），**不可使用** Token Plan 专属 Key（`sk-sp-xxx`）；后者仅用于模型调用抵扣 Credits | [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) |
| `Authorization Header` | `Authorization: Bearer ${DASHSCOPE_API_KEY}`，环境变量需设为 `DASHSCOPE_API_KEY` | [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) |
| `MCP URL` | 各 Harness 工具的 MCP 接入地址（如 `https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp`），在控制台“我的订阅 > Harness 权益”页签获取 | [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) |
| `tool_choice` / `thinking_budget` | `auto` 模型不支持 Anthropic 或 OpenAI 兼容的推理控制参数 | [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) |

## 使用方式

1. **前提条件**：
   - 订阅 Standard 或 Pro 套餐（Lite/ Essential 不含 Harness 权益）；
   - 获取百炼 API Key（`sk-xxx`），非 `sk-sp-xxx`；
   - 确保地域为华北2（北京）。

2. **接入流程**：
   - 登录百炼控制台 → 进入 **我的订阅** → 切换至 **Harness 权益** 页签；
   - 查看可用工具及对应 MCP URL；
   - 根据本地 Agent 类型（如 Claude Code、Qwen Code、Codex、OpenCode）配置 MCP 服务，示例见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) 中“手动接入”章节；
   - 设置环境变量 `DASHSCOPE_API_KEY=your_sk_key`（Linux/macOS）或 `$env:DASHSCOPE_API_KEY="..."`（PowerShell）。

3. **调用验证**：
   - 在 Agent 内执行 `/mcp` 或 `/mcps` 命令确认服务状态为 `connected`；
   - 发起请求时，MCP 协议自动匹配账号下已订阅的 Harness 权益并应用额度与折扣。

## 限制和注意事项

- **地域限制**：Token Plan 个人版（含 Harness 权益）**仅支持华北2（北京）地域**，跨地域调用将失败。
- **额度规则**：
  - 每月免费额度按订阅周期发放，**不结转、不累计**；
  - 升配时剩余额度按公式折算（见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)#额度升配）；
  - Harness 权益与模型 Credits、用量包三者完全独立，互不抵扣。
- **退订与生命周期**：
  - 个人版**不支持自助退订**；订阅到期后 Harness 权益自动终止；
  - 续费/升配不影响当前周期权益发放节奏，以控制台实时展示为准。
- **模型变更**：
  - `qwen4-max-preview` 已下线，请求自动路由至 `qwen4-max`，按后者计费（见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)#支持的模型）；
  - `decision-model-preview` 当前调用免费，但属限时能力，后续可能调整。

## 来源文档

- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)
- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)


