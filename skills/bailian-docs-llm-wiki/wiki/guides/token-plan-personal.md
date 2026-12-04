# token plan personal

Token Plan 个人版是百炼面向个人开发者的订阅制套餐，按 Credits 计量模型调用，分为 Lite、Essential、Standard、Pro 四档，仅支持华北2（北京）地域。Standard 与 Pro 在模型 Credits 之外附赠 Harness 权益，用于联网搜索、图像生成、语音合成等 AgentStudio 工具，独立计量、不占用 Credits。本文汇总套餐档位、支持模型、两类 API Key 的区别、Harness 工具接入方式与关键限制。

## 套餐档位与权益

| 项目 | Lite | Essential | Standard | Pro |
| --- | --- | --- | --- | --- |
| 定价 | 39 元/月（新用户限时 19.5 元/月） | 79 元/月（新用户限时 39.5 元/月） | 139 元/月 | 312 元/月 |
| 每月限额 | 20,000 Credits | 45,000 Credits | 80,000 Credits | 200,000 Credits |
| 并发 Agent | 1-2 个 | 2-3 个 | 3-4 个 | 6-8 个 |
| Harness 权益 | 无 | 见下方注意 | 有 | 有 |

- **用量包**：100 元/个/月，含 20,000 Credits，需先有有效套餐，最多同时持有 5 个，有效期 1 个月，到期作废、不退款；仅补充模型 Credits，不能抵扣 Harness 费用。
- **额度调整**：2026-11-09 20:00（UTC+8）起四档额度上调，Pro 目录价与折扣价下调；存量订阅当前周期按新额度补齐，Pro 新价格于下一周期生效。
- **新用户限时价**：有效期至 2026-11-30 23:59:59（UTC+8），要求同一用户下全部账号均未购买过个人版。

档位、定价与权益矩阵详见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。

> **注意**：两篇文档对 Essential 是否含 Harness 权益的表述不一致——[个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) 的权益列写 Essential「赠送 Harness 权益」，而 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) 明确「Lite 与 Essential 套餐不包含 Harness 权益」。以控制台订阅页展示为准。

## 支持的模型

模型调用使用 Token Plan 专属 API Key（`sk-sp-xxx`），按 Credits 抵扣。

| 系列 | 模型 ID |
| --- | --- |
| 千问 | `auto`、`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max`、`qwen3.7-plus`、`qwen3.6-flash`、`qwen-image-3.0-pro`、`qwen-audio-3.0-tts-plus`、`qwen-audio-3.0-realtime-plus`、`qwen-audio-3.0-asr-flash` |
| 万相 | `wan2.7-image`、`wan2.7-image-pro`、`wan3.0-video` |
| DeepSeek | `deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731` |
| 智谱 AI | `glm-5.3`、`glm-5.2` |
| HappyHorse | `happyhorse-1.1-i2v`、`happyhorse-1.1-t2v`、`happyhorse-1.1-r2v` |
| 领域模型 | `decision-model`（消耗 Credits）、`decision-model-preview`（限时免费，即将下线） |

关键参数与计费行为：

- `auto`：按请求内容自动匹配底层模型；**不支持** `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）、`thinking_budget`（OpenAI 兼容）。
- **夜间折扣**：每晚 22:00–次日 08:00，`qwen3.8-max`/`qwen3.8-flash` 4 折；`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017` 5 折。
- **模型内置工具**：`web_search`、`web_search_image`、`image_search`、`web_extractor`、`code_interpreter`，通过 Responses API 调用模型时自动触发，按 Credits 抵扣，无需单独接入（与 Harness 工具是两套计量体系）。

> **注意**：`qwen4-max-preview` 已下线，旧模型 ID 仍可调用但自动路由至 `qwen4-max`，按 `qwen4-max` 标准价计费（预览期限时折扣不再适用，费用可能上升）。建议直接把配置中的模型 ID 改为 `qwen4-max`。另 `decision-model-preview` 虽标注限时免费，但已列入即将下线公告，不宜用于长期依赖。

## Harness 权益

### 计量规则

- 免费额度按订阅月发放，**不结转**；用尽后超出部分按原目录价 **88 折**后付费。
- 独立计量，不从套餐 Credits 或用量包抵扣。
- 抵扣顺序：服务自身免费额度（试用/新用户额度）→ Token Plan 附赠权益额度 → 折扣价按量计费。
- 团队版不支持 Harness 权益。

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
| 视频生成、知识库 RAG、记忆库 Memory、托管智能体、云沙箱 Harness Agent | — | — |

「—」表示无免费额度，仅享 88 折。完整清单与折后单价见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)，数值以控制台订阅页为准。

### 两类 API Key 不可混用

| 用途 | Key 格式 | 计量 |
| --- | --- | --- |
| 模型调用 | `sk-sp-xxx`（Token Plan 专属） | 扣套餐 Credits |
| Harness / MCP 服务 | `sk-xxx`（百炼 API Key）+ 百炼标准 Base URL | 扣 Harness 权益额度，超出走 88 折按量账单 |

系统自动识别账号下的 Token Plan 订阅并应用附赠权益，调用 Harness 时无需切换到专属凭证。

### 接入方式

各工具支持 MCP、CLI、API、SDK，具体以控制台 **我的订阅 > Harness 权益** 页签的工具卡片标注为准。流程：查看可用工具 → 点击「说明文档 / AI Native 接入」→「前往控制台」获取凭证。

以联网搜索增强版为例，MCP 端点为 `https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp`，类型 HTTP Streamable，请求头 `Authorization: Bearer YOUR_API_KEY`（`sk-xxx`）。

```bash
# Claude Code
claude mcp add EnhancedSearch https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp \
  -t http -H "Authorization: Bearer YOUR_API_KEY"
# 进入后执行 /mcp 确认状态为 connected

# OpenCode
opencode mcp add EnhancedSearch --url https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp \
  --header "Authorization=Bearer YOUR_API_KEY"
# 进入后执行 /mcps 确认 connected
```

Codex 不支持命令行设置鉴权头，需写入 `~/.codex/config.toml`：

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

环境变量 `DASHSCOPE_API_KEY` 设置：macOS/Linux `export`，PowerShell `$env:DASHSCOPE_API_KEY="..."`，CMD `set DASHSCOPE_API_KEY=...`。

AI Native 接入可将控制台生成的配置指令直接发给本地 Agent（Qoder、QwenWork、Claude Code、Codex），依赖百炼 CLI（`bl auth login --console`、`bl config show` 读取 `api_key`）；此方式资源创建在默认业务空间下。其他工具的 MCP 地址同样在 Harness 权益页签获取，配置方式一致，参见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

## 升级、续费与额度计算

- **升级**：仅支持升档，不重置订阅周期，已用 Credits 不清零；按剩余时间补缴差价，当前周期按额度差折算发放新增 Credits，下一订阅月起按新档位月额度计量。
- **Harness 额度升配公式**（向上取整，以控制台升级页为准）：

```text
剩余权益额度 =（原档位总次数 − 已用次数）+（新档位总次数 − 原档位总次数）× 剩余天数 ÷ 30
```

示例：Standard 100 次/月已用 20 次，升级到 Pro 500 次/月，剩余 10 天 → (100−20) + (500−100)×10÷30 ≈ 214 次。

- **续费**：支持包月/包季/包年，可切换续费周期或一次续多个周期；支持手动与自动续费。续费不增加当前周期额度。

## 限制与注意事项

- **地域**：仅华北2（北京）。
- **退订/降配**：个人版不支持自助退订，也不支持降配；需换低档位只能等到期后重新购买。Harness 权益随订阅失效而终止。
- **到期行为**：订阅到期后 API Key 不可用；重新购买成功后原 Key 恢复，无需在工具中重新配置。
- **额度不结转**：套餐月额度与 Harness 免费额度均按订阅周期发放，未用完不结转；用量包到期作废且不退款。
- **计量隔离**：Harness 调用不消耗 Credits，用量包也不能抵扣 Harness 费用；模型内置工具则相反，走 Credits。
- **额度查看**：控制台 **我的订阅** 页查看总额度、已用 Credits、重置时间；切换 **Harness 权益** 页签查看各工具剩余额度、发放状态与到期时间，点击「查看明细」看折后单价。
- 定价、额度、折扣与活动有效期均可能调整，以控制台页面和阿里云官方通知为准，详见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。

## 来源文档

- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)
- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)


