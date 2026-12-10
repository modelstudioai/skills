# token plan personal

Token Plan 个人版是百炼平台面向个人开发者的订阅制套餐，按月发放 Credits 额度用于模型调用，Standard 及以上档位额外附赠 Harness 权益（AgentStudio 工具的免费额度与后付费折扣）。本文汇总四档套餐的定价与额度、可用模型清单、两类 API Key 的区别、Harness 工具接入方式及订阅管理规则。详细条款见 [个人版](../../raw/token-plan-user-guide/token-plan-personal.md) 及其子文档。

## 套餐档位与关键参数

| 项目 | Lite | Essential | Standard | Pro |
| --- | --- | --- | --- | --- |
| 目录价 | 39 元/月 | 79 元/月 | 139 元/月 | 312 元/月 |
| 新用户限时价 | 19.5 元/月 | 39.5 元/月 | — | — |
| 每月限额 | 20,000 Credits | 45,000 Credits | 80,000 Credits | 200,000 Credits |
| 并发 Agent | 1–2 个 | 2–3 个 | 3–4 个 | 6–8 个 |
| Harness 权益 | 无 | 无 | 有 | 有 |

- **用量包**：100 元/个/月，含 20,000 Credits；需先有有效套餐，最多同时持有 5 个，有效期 1 个月，到期作废且不退款。仅补充模型 Credits，不能抵扣 Harness 费用。
- **新用户限时价**：有效期至 2027-01-01 00:00:00（UTC+8），要求同一用户下全部账号均未购买过个人版。
- **地域**：仅支持华北2（北京）。

> **注意**：[个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) 记载自 2026-11-09 20:00:00（UTC+8）起四档额度上调、Pro 目录价与官网折扣价下调，存量订阅在当前周期内补齐新额度，Pro 新价格于下一周期生效。上表为文档中的原始数值，实际额度与价格请以控制台订阅页为准。

## 支持的模型

按 Credits 抵扣，通过 Token Plan 专属 API Key 调用。

| 系列 | 模型 ID | 能力 |
| --- | --- | --- |
| 千问 | `auto` | 智能路由，按请求内容匹配底层模型 |
| 千问 | `qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-plus`、`qwen3.6-flash` | 推理、视觉理解、文本生成 |
| 千问 | `qwen3.7-max` | 推理、文本生成 |
| 千问 | `qwen-image-3.0-pro` / `qwen-audio-3.0-tts-plus` / `qwen-audio-3.0-realtime-plus` / `qwen-audio-3.0-asr-flash` | 图片生成 / 语音合成 / 实时语音对话 / 语音识别 |
| 万相 | `wan2.7-image`、`wan2.7-image-pro`、`wan3.0-video` | 图片、视频生成 |
| DeepSeek | `deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017` | 推理、视觉理解、文本生成 |
| DeepSeek | `deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731` | 推理、文本生成 |
| 智谱 AI | `glm-5.4`（含视觉）、`glm-5.3`、`glm-5.2` | 推理、文本生成 |
| HappyHorse / HappyWan | `happyhorse-1.1-i2v`、`happyhorse-1.1-t2v`、`happyhorse-1.1-r2v`、`happywan` | 视频生成 |
| 领域模型 | `decision-model`（消耗 Credits）、`decision-model-preview`（限时免费） | 决策/文本生成 |

**参数限制**：`auto` 不支持 `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）和 `thinking_budget`（OpenAI 兼容）。

**限时夜间折扣**：每晚 22:00–次日 08:00，`qwen3.8-max`、`qwen3.8-flash` 享 4 折；`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017` 享 5 折。

> **注意**：`qwen4-max-preview` 已下线，旧 ID 仍可调用但自动路由至 `qwen4-max`，预览期限时折扣不再适用，费用可能上升，建议直接改用 `qwen4-max`。`decision-model-preview` 也已标记即将下线，其"限时免费"策略随时可能终止，生产环境请使用 `decision-model`。

### 模型内置工具

模型自带能力，通过 Responses API 调用模型时自动触发，**按 Credits 抵扣**，无需单独接入：`web_search`（联网搜索）、`web_search_image`（文搜图）、`image_search`（图搜图）、`web_extractor`（网页抓取）、`code_interpreter`（代码解释器）。

> **注意**：模型内置工具与下文 Harness 权益中的同类工具（如联网搜索、代码解释器）是两条独立链路——前者走模型调用扣 Credits，后者走 MCP 扣 Harness 额度，不要混算成本。

## Harness 权益

Standard 与 Pro 套餐在 Credits 之外附赠，覆盖 AgentStudio 工具的每月免费额度 + 超出部分目录价 **88 折**后付费，**不占用 Credits 和用量包**。Lite、Essential 及团队版不含此权益。

| 工具 | Standard 每月额度 | Pro 每月额度 |
| --- | --- | --- |
| 联网搜索增强版 | 100 次 | 500 次 |
| 垂类搜索 | 100 次 | 500 次 |
| 网页解析 | 1,000 次 | 5,000 次 |
| 图像生成 | 20 张 | 50 张 |
| 语音合成 | 1 万字符 | 1 万字符 |
| 语音识别 | 5 小时 | 5 小时 |
| 代码解释器 | 100 次 | 500 次 |
| 视频生成、知识库 RAG、记忆库 Memory、托管智能体、云沙箱 Harness Agent | 无免费额度 | 无免费额度 |

无免费额度的工具仍享 88 折。**抵扣顺序**：服务自身免费额度（试用/新用户额度）→ Token Plan 附赠权益额度 → 折后按量计费。

**升级后额度折算**（向上取整）：

```text
剩余权益额度 =（原档位总次数 − 已用次数）+（新档位总次数 − 原档位总次数）× 剩余天数 ÷ 30
```

示例：Standard 100 次已用 20 次，升 Pro（500 次），剩余 10 天 → (100−20) + (500−100)×10÷30 ≈ 214 次。完整规则见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

## 使用方式

### 两类 API Key 不可混用

| Key 格式 | 用途 | 计量方式 |
| --- | --- | --- |
| `sk-sp-xxx` | Token Plan 专属 Key，模型调用 | 扣套餐 Credits / 用量包 |
| `sk-xxx` | 百炼标准 API Key，调用 Harness MCP 服务 | 扣 Harness 权益额度，超出走 88 折按量账单 |

Harness 服务使用百炼标准 Base URL，系统自动识别账号下的 Token Plan 订阅并应用附赠权益，无需切换凭证。

### 接入 Harness 工具

前提：已订阅 Standard/Pro；已在 AI 编程工具中完成接入配置；已获取百炼 API Key（`sk-xxx`）。

流程：控制台 **我的订阅 → Harness 权益** 页签查看工具 → 点击 **说明文档 / AI Native 接入 / 一键接入** 获取配置指令 → **前往控制台** 获取接入凭证。所有服务类型为 HTTP Streamable，请求头 `Authorization: Bearer ${DASHSCOPE_API_KEY}`。

以联网搜索增强版（`https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp`）为例：

```bash
# Claude Code
claude mcp add EnhancedSearch https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp \
  -t http -H "Authorization: Bearer YOUR_API_KEY"

# OpenCode
opencode mcp add EnhancedSearch --url https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp \
  --header "Authorization=Bearer YOUR_API_KEY"

# Codex（不支持命令行设鉴权头，需改配置文件）
codex mcp add EnhancedSearch --url https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp
```

Codex 在 `~/.codex/config.toml` 补充：

```toml
[mcp_servers.EnhancedSearch]
url = "https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp"
bearer_token_env_var = "DASHSCOPE_API_KEY"
```

Qwen Code 在 `~/.qwen/settings.json` 的 `mcpServers` 中添加：

```json
"EnhancedSearch": {
  "httpUrl": "https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp",
  "headers": { "Authorization": "Bearer YOUR_API_KEY" }
}
```

环境变量 `DASHSCOPE_API_KEY`：macOS/Linux 用 `export`，PowerShell 用 `$env:DASHSCOPE_API_KEY="..."`，CMD 用 `set`。配置后在 Claude Code 执行 `/mcp`、OpenCode 执行 `/mcps` 确认状态为 `connected`。其他工具的 MCP 地址同样在 Harness 权益页签的工具卡片获取，配置方式一致。

> **注意**：使用 AI Native 一键接入时，资源创建在**默认业务空间**下；多业务空间场景需自行确认归属。

### 订阅管理

- **升级**：仅支持升档，不重置订阅周期、已用 Credits 不清零；按剩余时间补缴差价，当前周期按额度差折算发放新增 Credits，下一订阅月起按新档位计量。
- **续费**：支持包月/包季/包年，可切换周期或一次续多个周期；支持手动与自动续费。续费不增加当前周期额度。
- **到期**：API Key 变为不可用；重新购买后原 Key 自动恢复，无需在工具中重新配置。
- **查看用量**：控制台 **我的订阅** 页查看总额度、已用 Credits、重置时间与消耗明细；Harness 剩余额度在 **Harness 权益** 页签查看。

## 限制和注意事项

- 仅支持华北2（北京）地域。
- **不支持自助退订**，也**不支持降配**；如需更低档位，只能等到期后重新购买。Harness 权益随订阅失效而终止。
- 每月免费额度按订阅周期发放，**未用完不结转**；用量包到期未使用额度自动作废且不退款。
- Harness 权益独立核算：不扣 Credits、不扣用量包；加量包也无法抵扣 Harness 超额费用。
- 各工具折后单价与折扣明细在控制台 Harness 权益页签点击"查看明细"；额度数值、折扣、活动有效期均以控制台与阿里云最新通知为准。

## 来源文档

- [个人版](../../raw/token-plan-user-guide/token-plan-personal.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal)
- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-harness-benefits)
- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal-overview)


