# token plan personal

Token Plan 个人版是百炼平台面向个人开发者的订阅制模型调用方案，以 Credits 计量模型消耗，按月发放额度。套餐分 Lite / Essential / Standard / Pro 四档，Standard 与 Pro 额外附赠 Harness 权益（AgentStudio 工具的免费额度与后付费折扣）。本文汇总套餐参数、支持的模型、两类 API Key 的使用方式及接入配置要点，详见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) 与 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

> **注意**：个人版目前仅支持**华北2（北京）**地域，Base URL 与控制台入口均需使用 `cn-beijing`。

## 套餐档位与关键参数

| 项目 | Lite | Essential | Standard | Pro |
| --- | --- | --- | --- | --- |
| 目录价 | 39 元/月 | 79 元/月 | 139 元/月 | 312 元/月 |
| 新用户限时价 | 19.5 元/月 | 39.5 元/月 | — | — |
| 每月限额 | 20,000 Credits | 45,000 Credits | 80,000 Credits | 200,000 Credits |
| 并发 Agent | 1–2 个 | 2–3 个 | 3–4 个 | 6–8 个 |
| Harness 权益 | 无 | 无 | 有 | 有 |

- **额度周期**：按订阅月计算，不按自然月；未用完的额度不结转。
- **用量包**：100 元/个/月，含 20,000 Credits。需先持有有效套餐，最多同时持有 5 个；有效期 1 个月，到期作废、不支持退款；不计入套餐月额度，也**不能**抵扣 Harness 服务费用。
- **订阅周期**：支持包月、包季、包年，可手动续费或开启自动续费；续费不增加当前周期额度。
- **升级**：仅支持向上升级，不重置订阅周期、已用 Credits 不清零，按剩余时间补缴差价并按额度差折算发放新增 Credits。
- **新用户限时价**：有效期至 2026-11-30 23:59:59（UTC+8），要求同一用户下全部账号均未购买过个人版。

> **注意**：[个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) 中的价格表仍标注 Pro 为 312 元/月，但同文说明自 2026-11-09 20:00:00（UTC+8）起四档额度上调、Pro 目录价与官网折扣价下调。存量订阅在当前周期内按新额度补齐（已用额度不变），Pro 新价格于下一订阅周期生效。**实际额度与价格以控制台订阅页为准**，不要硬编码上表数值做预算逻辑。

## 支持的模型

模型 ID 直接用于请求的 `model` 字段，消耗按 Credits 抵扣。

| 系列 | 模型 ID | 能力 |
| --- | --- | --- |
| 千问 | `auto` | 智能路由，按请求内容自动匹配底层模型 |
| 千问 | `qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-plus`、`qwen3.6-flash` | 推理、视觉理解、文本生成 |
| 千问 | `qwen3.7-max` | 推理、文本生成 |
| 千问 | `qwen-image-3.0-pro` / `qwen-audio-3.0-tts-plus` / `qwen-audio-3.0-realtime-plus` / `qwen-audio-3.0-asr-flash` | 图片生成 / 语音合成 / 实时语音对话 / 语音识别 |
| 万相 | `wan2.7-image`、`wan2.7-image-pro`、`wan3.0-video` | 图片生成、视频生成 |
| DeepSeek | `deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017` | 推理、视觉理解、文本生成 |
| DeepSeek | `deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731` | 推理、文本生成 |
| 智谱 AI | `glm-5.3`、`glm-5.2` | 推理、文本生成 |
| HappyHorse | `happyhorse-1.1-i2v`、`happyhorse-1.1-t2v`、`happyhorse-1.1-r2v` | 视频生成 |
| 领域模型 | `decision-model`（消耗 Credits）、`decision-model-preview`（限时免费，即将下线） | 文本生成、视觉理解 |

**参数限制**：`auto` 不支持 `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）和 `thinking_budget`（OpenAI 兼容）。需要显式控制思考预算或强制工具调用时，请指定具体模型 ID。

> **注意**：`qwen4-max-preview` 已下线。旧 ID 仍可调用，但请求自动路由至 `qwen4-max`，Credits 抵扣与用量统计均按 `qwen4-max` 计算，预览期限时折扣不再适用，**费用可能高于预览期**。建议尽快将配置中的模型 ID 改为 `qwen4-max`。

**限时夜间折扣**（22:00 – 次日 08:00）：`qwen3.8-max`、`qwen3.8-flash` 享 4 折；`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017` 享 5 折。活动内容与有效期可能调整，以页面最新公告为准。

## 模型内置工具

模型自带能力，通过 **Responses API** 调用模型时自动触发，无需单独接入，按 Credits 抵扣：

| 能力 | 工具名 |
| --- | --- |
| 联网搜索 | `web_search` |
| 文搜图 | `web_search_image` |
| 图搜图 | `image_search` |
| 网页抓取 | `web_extractor` |
| 代码解释器 | `code_interpreter` |

> **注意**：模型内置工具（走 Responses API、扣 Credits）与 Harness 权益工具（走 MCP、独立计量）是两条不同链路，即使功能名称相近（如联网搜索、代码解释器）也不共享额度，选型时需明确区分。

## Harness 权益（Standard / Pro）

Harness 权益覆盖 AgentStudio 工具，**独立计量，不占用套餐 Credits 和用量包**。免费额度用尽后按原目录价 **88 折**后付费。Lite / Essential 及团队版不含此权益。

| 工具 | Standard 每月额度 | Pro 每月额度 |
| --- | --- | --- |
| 联网搜索增强版 | 100 次 | 500 次 |
| 垂类搜索 | 100 次 | 500 次 |
| 网页解析 | 1,000 次 | 5,000 次 |
| 图像生成 | 20 张 | 50 张 |
| 语音合成 | 1 万字符 | 1 万字符 |
| 语音识别 | 5 小时 | 5 小时 |
| 代码解释器 | 100 次 | 500 次 |
| 视频生成、知识库 RAG、记忆库 Memory、托管智能体、云沙箱 Harness Agent | — | — |

“—”表示无每月免费额度，仅享 88 折后付费。

**抵扣顺序**：服务自身的免费/试用额度 → Token Plan 附赠权益额度 → 折扣价按量计费。

**升级后剩余额度**（向上取整，以控制台展示为准）：

```text
剩余权益额度 =（原档位总次数 − 已用次数）+（新档位总次数 − 原档位总次数）× 剩余天数 ÷ 30
```

例：Standard 每月 100 次、已用 20 次，升级到 Pro（500 次），剩余 10 天 → `(100−20) + (500−100)×10÷30 ≈ 214` 次。

## 使用方式

### 两类 API Key 不可混用

| 用途 | Key 格式 | 计量方式 |
| --- | --- | --- |
| 模型调用 | `sk-sp-xxx`（Token Plan 专属） | 扣套餐 Credits / 用量包 |
| Harness 工具（MCP 服务） | `sk-xxx`（百炼标准 API Key） | 扣 Harness 权益额度，超出走 88 折按量账单 |

系统会自动识别账号下的 Token Plan 订阅并应用附赠权益，调用 Harness 服务时无需切换到专属凭证。

### 接入 Harness 工具

1. 控制台 **我的订阅 > Harness 权益** 页签查看可用工具与剩余额度。
2. 在工具卡片点击 **说明文档** / **AI Native 接入** / **一键接入** 获取配置指令。
3. 各工具支持 MCP、CLI、API、SDK，具体以卡片标注为准。

以联网搜索增强版为例，MCP 端点为 `https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp`，类型 HTTP Streamable，请求头 `Authorization: Bearer YOUR_API_KEY`（`sk-xxx`）。

```bash
# Claude Code
claude mcp add EnhancedSearch https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp \
  -t http -H "Authorization: Bearer YOUR_API_KEY"

# OpenCode
opencode mcp add EnhancedSearch --url https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp \
  --header "Authorization=Bearer YOUR_API_KEY"
```

Codex 不支持命令行设置鉴权头，需在 `~/.codex/config.toml` 中配置：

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

配置完成后在客户端执行 `/mcp`（Claude Code）或 `/mcps`（OpenCode）确认状态为 `connected`。更多客户端配置见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

> **说明**：使用 AI Native 一键接入时，资源创建在默认业务空间下。

## 限制与注意事项

- **地域**：仅华北2（北京）。
- **退订与降配**：个人版不支持自助退订，也不支持降配；如需更低档位，等到期后重新购买。Harness 权益随订阅失效终止。
- **到期行为**：订阅到期后 API Key 不可用；重新购买成功后原 Key 自动恢复，无需在工具中重新配置。
- **额度不结转**：套餐月额度与 Harness 每月免费额度均按订阅周期发放，未用完不累计到下期。
- **用量包边界**：只补充模型 Credits，不能抵扣 Harness 服务费用；到期作废且不退款。
- **模型下线风险**：`qwen4-max-preview` 已下线并路由至 `qwen4-max`，`decision-model-preview` 即将下线，生产配置应避免长期依赖 preview 版本 ID。
- **数据以控制台为准**：额度、价格、折扣、工具清单均可能随运营调整，建议在控制台 **我的订阅** 页核对后再写入成本估算逻辑。

## 来源文档

- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)
- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)


