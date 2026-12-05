# token plan personal

Token Plan 个人版是百炼平台面向个人开发者的订阅制模型调用方案，以 Credits 为统一计量单位，覆盖千问、DeepSeek、智谱等主流模型的推理与多模态能力。Standard 及 Pro 套餐额外附赠 Harness 权益，提供 AgentStudio 工具的独立免费额度与后付费折扣。本文汇总套餐档位、支持模型、接入方式及关键限制，供开发者快速查阅。

## 套餐档位与定价

个人版提供四档套餐，详见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)：

| 档位 | 月价（元） | 每月 Credits | 并发 Agent | Harness 权益 |
|------|-----------|-------------|-----------|-------------|
| Lite | 39 | 20,000 | 1–2 | ✗ |
| Essential | 79 | 45,000 | 2–3 | ✗ |
| Standard | 139 | 80,000 | 3–4 | ✓ |
| Pro | 312 | 200,000 | 6–8 | ✓ |

- **新用户限时价**：Lite 19.5 元/月、Essential 39.5 元/月，有效期至 2026-11-30，同一用户下全部账号均未购买过个人版时可享受。
- **用量包**：100 元/个/月，含 20,000 Credits，最多同时持有 5 个；不占用套餐月额度，有效期 1 个月，到期未用作废，不支持退款。需先有有效套餐才可购买。
- **额度调整**：2026-11-09 起四档额度上调，Pro 目录价下调；存量订阅当前周期按新额度补齐，Pro 新价格下一周期生效。

> **注意**：额度调整公告中的新价格与上表原始定价存在差异，实际价格以控制台页面为准。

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

### DeepSeek 系列

`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`（推理+视觉）、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`（推理+文本）。

### 其他模型

- **智谱 AI**：`glm-5.4`（推理+视觉）、`glm-5.3`、`glm-5.2`
- **万相**：`wan2.7-image`、`wan2.7-image-pro`（图片生成）、`wan3.0-video`（视频生成）
- **HappyHorse**：`happyhorse-1.1-i2v` / `t2v` / `r2v`（视频生成）
- **领域模型**：`decision-model`（消耗 Credits）、`decision-model-preview`（限时免费，即将下线）

> **注意**：`qwen4-max-preview` 已下线，原 ID 仍可调用但自动路由至 `qwen4-max`，预览期折扣不再适用，建议更新配置中的模型 ID。参见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) 中的模型升级通知。

### 限时夜间折扣

每晚 22:00–次日 08:00：
- `qwen3.8-max`、`qwen3.8-flash` → **4 折**
- `deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017` → **5 折**

### 模型内置工具

通过 Responses API 调用时自动触发，按 Credits 抵扣：

| 工具名称 | 能力 |
|----------|------|
| `web_search` | 联网搜索 |
| `web_search_image` | 文搜图 |
| `image_search` | 图搜图 |
| `web_extractor` | 网页抓取 |
| `code_interpreter` | 代码解释器 |

## Harness 权益

Standard 与 Pro 套餐附赠，独立于 Credits 计量。详见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

### 核心规则

- 每月免费额度按订阅周期发放，未用完不结转。
- 免费额度用尽后，超出部分按原目录价 **88 折**后付费。
- **不占用**套餐 Credits 和用量包。
- Lite / Essential 不包含此权益。

### 各工具每月免费额度

| 工具 | Standard | Pro |
|------|----------|-----|
| 联网搜索增强版 | 100 次 | 500 次 |
| 垂类搜索 | 100 次 | 500 次 |
| 网页解析 | 1,000 次 | 5,000 次 |
| 图像生成 | 20 张 | 50 张 |
| 语音合成 | 1 万字符 | 1 万字符 |
| 语音识别 | 5 小时 | 5 小时 |
| 代码解释器 | 100 次 | 500 次 |
| 视频生成 / 知识库 RAG / 记忆库 / 托管智能体 / 云沙箱 | — | — |

"—"表示无免费额度，仍享 88 折。

### API Key 区分

| 用途 | Key 格式 | 说明 |
|------|---------|------|
| 模型调用（Credits 抵扣） | `sk-sp-xxx` | Token Plan 专属 Key |
| Harness 工具调用（MCP 服务） | `sk-xxx` | 百炼标准 API Key |

两者**不可混用**。Harness 服务使用百炼标准 Key + 标准 Base URL，系统自动识别订阅并应用权益。

### 接入方式

Harness 工具通过 MCP 协议接入，支持 AI Native 一键配置和手动配置两种方式。

**手动接入示例（联网搜索增强版）**：

MCP 地址：`https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp`，类型 HTTP Streamable，请求头 `Authorization: Bearer YOUR_API_KEY`。

```bash
# Claude Code
claude mcp add EnhancedSearch https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp -t http -H "Authorization: Bearer YOUR_API_KEY"

# OpenCode
opencode mcp add EnhancedSearch --url https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp --header "Authorization=Bearer YOUR_API_KEY"
```

Codex 需在 `~/.codex/config.toml` 中配置 `bearer_token_env_var = "DASHSCOPE_API_KEY"` 并设置环境变量；Qwen Code 在 `~/.qwen/settings.json` 的 `mcpServers` 中添加 `httpUrl` 和 `headers`。其他工具的 MCP 地址在控制台 **我的订阅 > Harness 权益** 页签获取。

### 升级后额度计算

```
剩余权益额度 = (原档位总次数 − 已用次数) + (新档位总次数 − 原档位总次数) × 剩余天数 ÷ 30
```

向上取整。例：Standard 100 次已用 20 次，升 Pro 500 次，剩余 10 天 → (100−20) + (500−100)×10÷30 ≈ 214 次。

## 订阅管理

- **升级**：支持低→高，不重置周期，已用 Credits 不清零；按剩余时间补缴差价，新增额度按天折算。
- **续费**：支持包月/包季/包年，可切换周期或一次续多个周期；续费不增加当前周期额度。支持手动和自动续费。
- **退订**：个人版**不支持退订**。
- **降配**：不支持，需到期后重新购买低档位。
- **到期处理**：API Key 变为不可用；重新购买后原 Key 恢复，无需重新配置工具。

## 限制与注意事项

1. **地域限制**：仅支持**华北2（北京）**地域。
2. **额度用尽**：月额度用完后可购买用量包补充，或等待下一订阅周期重置。
3. **Harness 抵扣顺序**：先扣服务自身免费额度 → 再扣 Token Plan 附赠权益额度 → 超出按折扣价按量计费。
4. **用量包不能抵扣 Harness 费用**，两者独立核算。
5. `auto` 模型不支持 `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）和 `thinking_budget`（OpenAI 兼容）参数。
6. `decision-model-preview` 即将下线，建议迁移至 `decision-model`。
7. Grok Build 与 Cursor 指同一工具（原名 Cursor）。

更多套餐入口与导航见 [个人版](../../raw/token-plan-user-guide/token-plan-personal.md)。

## 来源文档

- [个人版](../../raw/token-plan-user-guide/token-plan-personal.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal)
- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal-overview)
- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-harness-benefits)



