# token plan personal

Token Plan 个人版是百炼平台面向个人开发者的订阅制模型调用方案，提供四档套餐（Lite / Essential / Standard / Pro），按月发放 Credits 额度用于抵扣模型调用费用。Standard 与 Pro 套餐额外附赠 Harness 权益，覆盖 AgentStudio 工具的免费额度与后付费折扣，独立于 Credits 计量。本文汇总套餐定价、支持模型、Harness 权益接入方式及关键限制。

## 套餐档位与定价

| 项目 | Lite | Essential | Standard | Pro |
|------|------|-----------|----------|-----|
| 月价 | 39 元 | 79 元 | 139 元 | 312 元 |
| 新用户限时价 | 19.5 元/月 | 39.5 元/月 | — | — |
| 每月 Credits | 20,000 | 45,000 | 80,000 | 200,000 |
| 并发 Agent | 1–2 | 2–3 | 3–4 | 6–8 |
| Harness 权益 | ✗ | ✗ | ✓ | ✓ |

- **新用户限时价**有效期至 2026-11-30 23:59:59（UTC+8），同一用户下全部账号均未购买过个人版时可享受。
- **用量包**：100 元/个/月，含 20,000 Credits，最多同时持有 5 个；有效期 1 个月，到期未用作废，不退款。需先有有效套餐。
- **额度调整**：2026-11-09 起四档额度上调，Pro 目录价下调；存量订阅当前周期按新额度补齐，Pro 新价格下一周期生效。

详见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。

## 支持的模型

### 千问系列

| Model ID | 能力 |
|----------|------|
| `auto` | 智能路由，自动匹配底层模型（不支持 `tool_choice`、`thinking.budget_tokens`、`thinking_budget`） |
| `qwen4-max` | 推理、视觉理解、文本生成 |
| `qwen3.8-max` / `qwen3.8-flash` | 推理、视觉理解、文本生成 |
| `qwen3.7-max` | 推理、文本生成 |
| `qwen3.7-plus` / `qwen3.6-flash` | 推理、视觉理解、文本生成 |
| `qwen-image-3.0-pro` | 图片生成 |
| `qwen-audio-3.0-tts-plus` | 语音合成 |
| `qwen-audio-3.0-realtime-plus` | 实时语音对话 |
| `qwen-audio-3.0-asr-flash` | 语音识别 |

### DeepSeek

`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`（推理+视觉）、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`（推理+文本）。

### 其他

- **万相**：`wan2.7-image` / `wan2.7-image-pro`（图片）、`wan3.0-video`（视频）
- **智谱 AI**：`glm-5.3`、`glm-5.2`
- **HappyHorse**：`happyhorse-1.1-i2v` / `t2v` / `r2v`（视频生成）
- **领域模型**：`decision-model`（消耗 Credits）、`decision-model-preview`（限时免费，即将下线）

> **注意**：`qwen4-max-preview` 已下线，原 ID 仍可调用但自动路由至 `qwen4-max`，按标准价计费（预览期折扣不再适用）。建议更新配置中的模型 ID。

### 限时夜间折扣

每晚 22:00–次日 08:00：
- `qwen3.8-max`、`qwen3.8-flash` → **4 折**
- `deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017` → **5 折**

### 模型内置工具

通过 Responses API 调用时自动触发，按 Credits 抵扣：`web_search`、`web_search_image`、`image_search`、`web_extractor`、`code_interpreter`。

完整模型列表参见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。

## Harness 权益（Standard / Pro）

Harness 权益独立于套餐 Credits，使用**百炼 API Key**（`sk-xxx`）调用 MCP 服务，不从 Credits 或用量包抵扣。

### 每月免费额度

| 工具 | Standard | Pro |
|------|----------|-----|
| 联网搜索增强版 | 100 次 | 500 次 |
| 垂类搜索 | 100 次 | 500 次 |
| 网页解析 | 1,000 次 | 5,000 次 |
| 图像生成 | 20 张 | 50 张 |
| 语音合成 | 1 万字符 | 1 万字符 |
| 语音识别 | 5 小时 | 5 小时 |
| 代码解释器 | 100 次 | 500 次 |
| 视频生成 / 知识库 RAG / Memory / Managed Agent / Harness Agent | — | — |

"—"表示无免费额度，仍享 **88 折**后付费。免费额度用尽后超出部分按原目录价 88 折计费。

### 抵扣顺序

服务自身免费额度 → Token Plan 附赠权益额度 → 88 折按量计费。

### 升级额度计算

```
剩余权益额度 = (原档位总次数 − 已用次数) + (新档位总次数 − 原档位总次数) × 剩余天数 ÷ 30
```

向上取整。示例：Standard 100 次已用 20 次，升 Pro 500 次，剩余 10 天 → (100−20) + (500−100)×10÷30 ≈ 214 次。

详见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

## 接入方式

### API Key 区分

| 用途 | Key 格式 | 说明 |
|------|----------|------|
| 模型调用（Credits 抵扣） | `sk-sp-xxx` | Token Plan 专属 Key |
| Harness 工具（MCP 服务） | `sk-xxx` | 百炼标准 API Key |

两者不可混用。

### Harness 工具接入示例（联网搜索增强版）

MCP 地址：`https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp`，类型 HTTP Streamable。

**Claude Code：**
```bash
claude mcp add EnhancedSearch https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp -t http -H "Authorization: Bearer YOUR_API_KEY"
```

**Codex：**
```toml
# ~/.codex/config.toml
[mcp_servers.EnhancedSearch]
url = "https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp"
bearer_token_env_var = "DASHSCOPE_API_KEY"
```

**Qwen Code：**
```json
// ~/.qwen/settings.json → mcpServers
"EnhancedSearch": {
  "httpUrl": "https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp",
  "headers": { "Authorization": "Bearer YOUR_API_KEY" }
}
```

**OpenCode：**
```bash
opencode mcp add EnhancedSearch --url https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp --header "Authorization=Bearer YOUR_API_KEY"
```

也可通过 AI Native 接入：在控制台 Harness 权益页签点击"一键接入"，复制配置指令发给本地 Agent（支持 Qoder、QwenWork、Claude Code、Codex）。

其他工具的 MCP 地址在控制台 **我的订阅 > Harness 权益** 页签获取，配置方式相同。完整接入流程见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

## 订阅管理

- **升级**：低档→高档，不重置周期，已用 Credits 不清零；按剩余时间补缴差价，新增额度按天折算。
- **续费**：支持包月/包季/包年，可切换周期、一次续多个周期；支持手动和自动续费。续费不增加当前周期额度。
- **退订**：不支持自助退订。
- **降配**：不支持，需到期后重新购买低档位。
- **到期处理**：API Key 失效；重新购买后原 Key 恢复可用，无需重新配置。

## 限制与注意事项

- **地域**：仅支持华北2（北京）。
- **额度不结转**：套餐月额度和 Harness 免费额度均按订阅周期发放，未用完不累积。
- **用量包不抵扣 Harness**：用量包仅补充模型 Credits，Harness 超出部分走按量账单。
- **`auto` 模型参数限制**：不支持 `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）、`thinking_budget`（OpenAI 兼容）。
- **Grok Build 即 Cursor**：文档中 Grok Build 与 Cursor 指同一工具。

## 来源文档

- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)
- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)


