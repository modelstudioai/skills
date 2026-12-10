# token plan personal

Token Plan 个人版是百炼面向个人开发者的订阅制套餐，按订阅月发放 Credits 额度，用于抵扣模型调用消耗，并可直接在主流 AI 编程工具与客户端中使用。套餐分为 Lite、Essential、Standard、Pro 四档，其中 Standard 与 Pro 额外附赠 Harness 权益（AgentStudio 工具的每月免费额度与后付费折扣），该部分独立计量、不占用 Credits。个人版目前仅支持**华北2（北京）**地域。

## 套餐档位与额度

详见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。

| 项目 | Lite | Essential | Standard | Pro |
| --- | --- | --- | --- | --- |
| 目录价 | 39 元/月 | 79 元/月 | 139 元/月 | 312 元/月 |
| 新用户限时价 | 19.5 元/月 | 39.5 元/月 | — | — |
| 每月限额 | 20,000 Credits | 45,000 Credits | 80,000 Credits | 200,000 Credits |
| 并发 Agent | 1–2 个 | 2–3 个 | 3–4 个 | 6–8 个 |
| Harness 权益 | 无 | 无 | 有 | 有 |

- **用量包**：100 元/个/月，含 20,000 Credits。需先有有效套餐才能购买，最多同时持有 5 个；有效期 1 个月，到期未用作废，不支持退款；仅补充模型 Credits，不能抵扣 Harness 费用。
- **新用户限时价**：有效期至 2027-01-01 00:00:00（UTC+8），要求同一用户下全部账号均未购买过个人版。
- **额度调整**：2026-11-09 20:00:00（UTC+8）起四档额度上调、Pro 目录价与折扣价下调；存量订阅在当前周期补齐新额度，Pro 新价格自下一订阅周期生效。

> **注意**：[个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) 的套餐权益表中，Essential 与 Standard 行均写有"赠送 Harness 权益"，而 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) 明确说明"Lite 与 Essential 套餐不包含 Harness 权益"。以 Harness 权益文档及控制台订阅页展示为准。

## 支持的模型

模型调用按 Credits 抵扣，主要模型 ID 如下（完整列表见原文档）：

| 系列 | 代表模型 ID | 能力 |
| --- | --- | --- |
| 千问 | `auto`、`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-flash` | 推理 / 视觉理解 / 文本生成 |
| 千问多模态 | `qwen-image-3.0-pro`、`qwen-audio-3.0-tts-plus`、`qwen-audio-3.0-realtime-plus`、`qwen-audio-3.0-asr-flash` | 图片生成 / 语音合成 / 实时语音 / 语音识别 |
| 万相 | `wan2.7-image`、`wan2.7-image-pro`、`wan3.0-video` | 图片、视频生成 |
| DeepSeek | `deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731` | 推理 / 文本生成（部分支持视觉） |
| 智谱 AI | `glm-5.4`、`glm-5.3`、`glm-5.2` | 推理 / 文本生成 |
| HappyHorse / HappyWan | `happyhorse-1.1-i2v`、`happyhorse-1.1-t2v`、`happyhorse-1.1-r2v`、`happywan` | 视频生成 |
| 领域模型 | `decision-model`、`decision-model-preview` | 决策模型 |

关键调用约束与计费提示：

- `auto` 为平台智能路由模型，**不支持** `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）与 `thinking_budget`（OpenAI 兼容）参数。
- 限时夜间折扣：每晚 22:00–次日 08:00，`qwen3.8-max`、`qwen3.8-flash` 享 4 折；`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017` 享 5 折。
- `decision-model` 调用消耗 Credits；`decision-model-preview` 限时免费但已公告即将下线，不建议在新项目中依赖。

> **注意**：`qwen4-max-preview` 已下线。旧模型 ID 仍可调用，但请求自动路由至 `qwen4-max`，按 `qwen4-max` 标准价计费（预览期限时折扣不再适用，费用可能上升）。请将配置中的模型 ID 更新为 `qwen4-max`。

## 模型内置工具

模型自带能力，通过 Responses API 调用模型时自动触发，**按 Credits 抵扣**，无需单独接入：

| 能力 | 工具名 |
| --- | --- |
| 联网搜索 | `web_search` |
| 文搜图 | `web_search_image` |
| 图搜图 | `image_search` |
| 网页抓取 | `web_extractor` |
| 代码解释器 | `code_interpreter` |

## Harness 权益（Standard / Pro）

Harness 权益覆盖 AgentStudio 工具，独立计量，不从套餐 Credits 或用量包抵扣。规则详见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

### 每月免费额度

| 工具 | Standard | Pro |
| --- | --- | --- |
| 联网搜索增强版 | 100 次 | 500 次 |
| 垂类搜索 | 100 次 | 500 次 |
| 网页解析 | 1,000 次 | 5,000 次 |
| 图像生成 | 20 张 | 50 张 |
| 语音合成 | 1 万字符 | 1 万字符 |
| 语音识别 | 5 小时 | 5 小时 |
| 代码解释器 | 100 次 | 500 次 |
| 视频生成 / 知识库 RAG / 记忆库 Memory / Managed Agent / Harness Agent | 无免费额度 | 无免费额度 |

无免费额度的工具仍享**后付费 88 折**。额度数值与折扣以控制台订阅页展示为准。

### 抵扣顺序

1. 服务自身的免费额度（试用 / 新用户额度）；
2. Token Plan 附赠的 Harness 权益额度；
3. 额度用尽后按目录价 88 折走按量账单。

### 升级后的额度折算

```text
剩余权益额度 =（原档位总次数 − 已用次数）+（新档位总次数 − 原档位总次数）× 剩余天数 ÷ 30
```

结果向上取整。示例：Standard 100 次已用 20 次，升级到 Pro（500 次），剩余 10 天 → (100−20) + (500−100)×10÷30 ≈ 214 次。

## 使用方式

### API Key 区分（关键）

| 凭证 | 格式 | 用途 | 计费 |
| --- | --- | --- | --- |
| Token Plan 专属 API Key | `sk-sp-xxx` | 模型调用 | 抵扣套餐 Credits |
| 百炼 API Key | `sk-xxx` | 调用 Harness MCP 服务 | 计入 Harness 权益额度 / 88 折 |

两者**不可混用**。Harness 使用百炼标准 Base URL，系统自动识别账号下的 Token Plan 订阅并应用附赠权益。

### 接入 Harness 工具

1. 控制台 **我的订阅 > Harness 权益** 页签查看可用工具与剩余额度；
2. 在工具卡片点击 **说明文档** / **AI Native 接入** / **一键接入** 获取配置指令；
3. 点击 **前往控制台** 获取接入凭证。

AI Native 接入依赖百炼 CLI：

```bash
bl auth login --console
bl config show   # 读取 config_file 中的 api_key
```

手动接入时将 MCP 配置写入本地 Agent 全局配置，类型为 HTTP Streamable，请求头 `Authorization: Bearer ${DASHSCOPE_API_KEY}`。以联网搜索增强版（`https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp`）为例：

```bash
# Claude Code
claude mcp add EnhancedSearch https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp -t http -H "Authorization: Bearer YOUR_API_KEY"

# OpenCode
opencode mcp add EnhancedSearch --url https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp --header "Authorization=Bearer YOUR_API_KEY"

# Codex（不支持命令行设鉴权头，需写入 ~/.codex/config.toml）
codex mcp add EnhancedSearch --url https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp
```

Codex 配置补充：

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

配置后在 Claude Code 执行 `/mcp`、OpenCode 执行 `/mcps`，确认状态为 `connected`。使用 AI Native 接入时，资源创建在默认业务空间下。

## 订阅管理

- **升级**：仅支持升档，不重置订阅周期，已用 Credits 不清零；按剩余时间补缴差价，当前周期按额度差折算发放新增 Credits，下一订阅月起按新档位月额度计量。
- **续费**：支持包月 / 包季 / 包年，可切换续费周期或一次续费多个周期；支持手动与自动续费。续费不增加当前周期额度。
- **到期**：订阅到期后 API Key 不可用；重新购买成功后原 API Key 自动恢复，无需在工具中重新配置。

## 限制与注意事项

- **地域**：仅支持华北2（北京）。
- **退订与降配**：个人版不支持自助退订，也不支持降配；如需更低档位，需到期后重新购买。Harness 权益随订阅失效而终止。
- **额度不结转**：每月免费额度按订阅周期发放，未用完不结转；用量包到期作废且不退款。
- **计量隔离**：Harness 权益与模型 Credits 互不混算，用量包不能抵扣 Harness 费用。
- **团队版**：不支持 Harness 权益。
- **工具命名**：Grok Build 原名 Cursor，二者指同一工具，查阅旧配置文档时注意对应关系。
- 价格、额度、折扣及活动有效期均可能调整，以控制台订阅页与阿里云官方通知为准。

更多入口与子文档索引见 [个人版](../../raw/token-plan-user-guide/token-plan-personal.md)。

## 来源文档

- [个人版](../../raw/token-plan-user-guide/token-plan-personal.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal)
- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-harness-benefits)
- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal-overview)


