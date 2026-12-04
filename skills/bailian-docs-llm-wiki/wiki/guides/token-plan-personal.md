# token plan personal

Token Plan 个人版是百炼平台面向开发者的订阅制套餐，提供按月发放的模型 Credits 额度，支持千问、DeepSeek、智谱等多系列模型调用。Standard 与 Pro 套餐额外附赠 Harness 权益，覆盖联网搜索、图像生成等 AgentStudio 工具的免费额度与后付费折扣。本文汇总套餐档位、支持模型、Harness 权益及接入方式等核心信息。

## 套餐档位与定价

| | Lite | Essential | Standard | Pro |
|---|---|---|---|---|
| **月价** | 39 元（新用户限时 19.5 元） | 79 元（新用户限时 39.5 元） | 139 元 | 312 元 |
| **每月 Credits** | 20,000 | 45,000 | 80,000 | 200,000 |
| **并发 Agent** | 1–2 | 2–3 | 3–4 | 6–8 |
| **Harness 权益** | ✗ | ✗ | ✓ | ✓ |

- **用量包**：100 元/个/月，含 20,000 Credits，最多同时持有 5 个，有效期 1 个月，到期未用作废，不支持退款。用量包仅补充模型 Credits，不抵扣 Harness 服务费用。
- **新用户限时价**有效期至 2026-11-30，需同一用户下全部账号均未购买过个人版。

详见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。

> **注意**：2026-11-09 起四档套餐额度上调，Pro 目录价下调。存量订阅在当前周期内按新额度补齐，Pro 新价格于下一周期生效。具体以控制台和官方通知为准。

## 支持的模型

### 千问系列

| Model ID | 能力 |
|---|---|
| `auto` | 智能路由，自动匹配底层模型（不支持 `tool_choice`、`thinking.budget_tokens`、`thinking_budget`） |
| `qwen4-max` | 推理、视觉理解、文本生成 |
| `qwen3.8-max` / `qwen3.8-flash` | 推理、视觉理解、文本生成 |
| `qwen3.7-max` | 推理、文本生成 |
| `qwen3.7-plus` | 推理、视觉理解、文本生成 |
| `qwen3.6-flash` | 推理、视觉理解、文本生成 |
| `qwen-image-3.0-pro` | 图片生成 |
| `qwen-audio-3.0-tts-plus` | 语音合成 |
| `qwen-audio-3.0-realtime-plus` | 实时语音对话 |
| `qwen-audio-3.0-asr-flash` | 语音识别 |

> **注意**：`qwen4-max-preview` 已下线，原 ID 仍可调用但自动路由至 `qwen4-max`，预览期限时折扣不再适用。建议更新配置中的模型 ID。

### DeepSeek 系列

`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`——均支持推理与文本生成，v4.1-flash 系列额外支持视觉理解。

### 其他系列

- **智谱 AI**：`glm-5.4`（视觉理解）、`glm-5.3`、`glm-5.2`
- **万相**：`wan2.7-image` / `wan2.7-image-pro`（图片生成）、`wan3.0-video`（视频生成）
- **HappyHorse**：`happyhorse-1.1-i2v` / `t2v` / `r2v`（视频生成）
- **领域模型**：`decision-model`（消耗 Credits）、`decision-model-preview`（限时免费，即将下线）

### 限时夜间折扣

每晚 22:00–次日 08:00：`qwen3.8-max`、`qwen3.8-flash` 享 **4 折**；`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017` 享 **5 折**。活动可能调整，以页面最新内容为准。

### 模型内置工具

通过 Responses API 调用模型时自动触发，按 Credits 抵扣，无需单独接入：

| 工具 | 名称 |
|---|---|
| 联网搜索 | `web_search` |
| 文搜图 | `web_search_image` |
| 图搜图 | `image_search` |
| 网页抓取 | `web_extractor` |
| 代码解释器 | `code_interpreter` |

完整模型列表参见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。

## Harness 权益

Standard 与 Pro 套餐在模型 Credits 之外附赠 Harness 权益，独立计量，**不占用套餐 Credits 或用量包**。

### 每月免费额度

| 工具 | Standard | Pro |
|---|---|---|
| 联网搜索增强版 | 100 次 | 500 次 |
| 垂类搜索 | 100 次 | 500 次 |
| 网页解析 | 1,000 次 | 5,000 次 |
| 图像生成 | 20 张 | 50 张 |
| 语音合成 | 1 万字符 | 1 万字符 |
| 语音识别 | 5 小时 | 5 小时 |
| 代码解释器 | 100 次 | 500 次 |
| 视频生成 / 知识库 RAG / 记忆库 / 托管智能体 / 云沙箱 | — | — |

"—"表示无免费额度，仍享 **88 折**后付费。额度数值以控制台订阅页为准。

### 计费规则

1. 先抵扣服务本身的免费额度（如产品自带试用额度）
2. 再抵扣 Token Plan 附赠的 Harness 权益额度
3. 权益用尽后按原目录价 **88 折**后付费

### API Key 区分

| 用途 | Key 格式 | 说明 |
|---|---|---|
| Harness 工具调用 | `sk-xxx`（百炼 API Key） | 调用 MCP 服务，消耗计入 Harness 权益 |
| 模型调用 | `sk-sp-xxx`（Token Plan 专属 Key） | 按 Credits 抵扣 |

两者**不可混用**。系统自动识别账号下的订阅并应用附赠权益。

### 升级后额度计算

```
剩余权益额度 = (原档位总次数 − 已用次数) + (新档位总次数 − 原档位总次数) × 剩余天数 ÷ 30
```

向上取整。例：Standard 100 次已用 20 次，升 Pro 500 次，剩余 10 天 → (100−20) + (500−100)×10÷30 ≈ **214 次**。

详见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

## 接入方式

### Harness 工具接入流程

1. 控制台 **我的订阅 → Harness 权益** 页签查看可用工具
2. 点击工具卡片的 **说明文档** 或 **AI Native 接入** 获取配置指令
3. 点击 **前往控制台** 获取接入凭证

各工具支持 MCP、CLI、API、SDK 等方式，以控制台标注为准。

### 手动 MCP 配置示例（联网搜索增强版）

MCP 地址：`https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp`，类型 HTTP Streamable，请求头 `Authorization: Bearer YOUR_API_KEY`（使用 `sk-xxx` 格式的百炼 API Key）。

**Claude Code：**
```bash
claude mcp add EnhancedSearch https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp -t http -H "Authorization: Bearer YOUR_API_KEY"
```

**Qwen Code**（`~/.qwen/settings.json` → `mcpServers`）：
```json
"EnhancedSearch": {
  "httpUrl": "https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp",
  "headers": { "Authorization": "Bearer YOUR_API_KEY" }
}
```

**Codex**（`~/.codex/config.toml`）：
```toml
[mcp_servers.EnhancedSearch]
url = "https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp"
bearer_token_env_var = "DASHSCOPE_API_KEY"
```

**OpenCode：**
```bash
opencode mcp add EnhancedSearch --url https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp --header "Authorization=Bearer YOUR_API_KEY"
```

其他工具的 MCP 地址在控制台 Harness 权益页签的工具卡片获取，配置方式相同。更多接入细节参见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

## 订阅管理

- **升级**：支持低档升高档，不重置当前周期，已用 Credits 不清零，按剩余时间补缴差价并折算发放新增额度。
- **续费**：支持包月/包季/包年，可手动或自动续费，续费不增加当前周期额度。
- **退订**：个人版暂不支持自助退订。
- **降配**：不支持，需到期后重新购买更低档位。
- **到期处理**：API Key 变为不可用；重新购买后原 Key 恢复，无需重新配置。

## 限制与注意事项

- **地域限制**：仅支持华北2（北京）。
- **额度不结转**：每月免费额度（含 Harness）按订阅周期发放，未用完不结转。
- **Lite / Essential 无 Harness 权益**；团队版不支持 Harness 权益。
- **`auto` 模型参数限制**：不支持 `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）、`thinking_budget`（OpenAI 兼容）。
- **`decision-model-preview` 即将下线**，当前限时免费，建议迁移至 `decision-model`。

## 来源文档

- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-harness-benefits)
- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal-overview)


