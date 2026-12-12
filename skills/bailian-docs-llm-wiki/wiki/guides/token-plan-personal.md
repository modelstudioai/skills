# token plan personal

Token Plan 个人版是百炼面向个人开发者的订阅制套餐，以 Credits 计量模型调用额度，分 Lite / Essential / Standard / Pro 四档，通过专属 API Key（`sk-sp-xxx`）在主流 AI 编程工具与 API 中调用文本、视觉、图像、语音、视频等模型。Standard 与 Pro 额外附赠 Harness 权益，覆盖 AgentStudio 工具的每月免费额度与后付费折扣，独立于 Credits 核算。套餐入口与子文档索引见 [个人版](../../raw/token-plan-user-guide/token-plan-personal.md)。

## 套餐档位与额度

| 项目 | Lite | Essential | Standard | Pro |
| --- | --- | --- | --- | --- |
| 目录价 | 39 元/月 | 79 元/月 | 139 元/月 | 312 元/月 |
| 新用户限时价 | 19.5 元/月 | 39.5 元/月 | — | — |
| 每月限额 | 20,000 Credits | 45,000 Credits | 80,000 Credits | 200,000 Credits |
| 并发 Agent | 1–2 | 2–3 | 3–4 | 6–8 |
| Harness 权益 | 无 | 无 | 有 | 有（额度更高） |

- **额度周期**：按订阅月计算，续费不增加当前周期额度；用尽后可购买用量包。
- **用量包**：100 元/个/月，含 20,000 Credits；需先有有效套餐，最多同时持有 5 个；不占用套餐月额度，有效期 1 个月，到期作废、不退款。
- **新用户限时价**：有效期至 2027-01-01 00:00:00（UTC+8），要求同一用户下全部账号均未购买过个人版。
- 详细规则见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。

> **注意**：原文记载 2026-11-09 20:00:00（UTC+8）起四档额度上调、Pro 目录价与折扣价下调；存量订阅在当前周期补齐额度，Pro 新价格下一周期生效。上表价格与额度以控制台实际页面为准，勿硬编码到成本估算逻辑中。

## 支持的模型

模型 ID 直接用于请求的 `model` 字段。

**千问**：`auto`（智能路由，推理/文本）、`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-plus`、`qwen3.6-flash`（推理+视觉+文本）、`qwen3.7-max`（推理+文本）、`qwen-image-3.0-pro`（图片生成）、`qwen-audio-3.0-tts-plus`（语音合成）、`qwen-audio-3.0-realtime-plus`（实时语音）、`qwen-audio-3.0-asr-flash`（语音识别）。

**万相**：`wan2.7-image`、`wan2.7-image-pro`（图片生成）、`wan3.0-video`（视频生成）。

**DeepSeek**：`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`（推理+视觉+文本）、`deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`（推理+文本）。

**智谱 AI**：`glm-5.4`（推理+视觉+文本）、`glm-5.3`、`glm-5.2`（推理+文本）。

**视频生成**：`happyhorse-1.1-i2v` / `-t2v` / `-r2v`、`happywan`。

**领域模型**：`decision-model`（文本+视觉，消耗 Credits）、`decision-model-preview`（文本，限时免费）。

> **注意**：`qwen4-max-preview` 已下线，旧 ID 仍可调用但自动路由至 `qwen4-max`，按 `qwen4-max` 标准价计费（预览期折扣失效，费用可能上升），建议直接改配置为 `qwen4-max`。`decision-model-preview` 虽标注限时免费，但已进入即将下线公告，新接入请使用 `decision-model`。

### 模型内置工具

通过 Responses API 调用模型时自动触发，按 Credits 抵扣，无需单独接入：`web_search`（联网搜索）、`web_search_image`（文搜图）、`image_search`（图搜图）、`web_extractor`（网页抓取）、`code_interpreter`（代码解释器）。

> **注意**：模型内置工具（如 `web_search`、`code_interpreter`）走 Credits 抵扣；而 Harness 权益中的“联网搜索增强版”“代码解释器”是独立的 MCP 服务，走 Harness 免费额度与折扣。两者名称相近但计费通道不同，不要混用。

## 关键参数与凭证

| 项 | 说明 |
| --- | --- |
| 地域 | 仅支持华北2（北京）`cn-beijing` |
| 模型调用 API Key | `sk-sp-xxx`（Token Plan 专属），按 Credits 抵扣 |
| Harness 调用 API Key | `sk-xxx`（百炼标准 API Key）+ 百炼标准 Base URL，走 Harness 权益 |
| MCP 传输类型 | HTTP Streamable |
| MCP 鉴权头 | `Authorization: Bearer ${DASHSCOPE_API_KEY}` |
| `auto` 模型限制 | 不支持 `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）、`thinking_budget`（OpenAI 兼容） |

两类 API Key 不可混用：`sk-sp-` 不用于 Harness 服务，`sk-` 不用于 Credits 抵扣。

**限时夜间折扣**（22:00–次日 08:00）：`qwen3.8-max`、`qwen3.8-flash` 4 折；`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017` 5 折。活动可能调整，以页面/公告为准。

## Harness 权益（Standard / Pro）

每月免费额度按月发放，用尽后按原目录价 **88 折**后付费；不占用套餐 Credits 与用量包。

| 工具 | Standard 每月额度 | Pro 每月额度 |
| --- | --- | --- |
| 联网搜索增强版 | 100 次 | 500 次 |
| 垂类搜索 | 100 次 | 500 次 |
| 网页解析 | 1,000 次 | 5,000 次 |
| 图像生成 | 20 张 | 50 张 |
| 语音合成 | 1 万字符 | 1 万字符 |
| 语音识别 | 5 小时 | 5 小时 |
| 代码解释器 | 100 次 | 500 次 |
| 视频生成 / 知识库 RAG / 记忆库 Memory / 托管智能体 / 云沙箱 | 无免费额度，仅 88 折 | 无免费额度，仅 88 折 |

**抵扣顺序**：服务自身免费额度（试用/新用户额度）→ Token Plan 附赠权益额度 → 超出部分按折扣价按量计费。

**升级后剩余额度**（向上取整）：

```text
剩余权益额度 =（原档位总次数 − 已用次数）+（新档位总次数 − 原档位总次数）× 剩余天数 ÷ 30
```

例：Standard 100 次已用 20 次，升 Pro（500 次），剩余 10 天 → (100−20) + (500−100)×10÷30 ≈ 214 次。完整说明见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

## 使用方式

### 接入 Harness 工具（MCP）

1. 控制台 **我的订阅 > Harness 权益** 页签查看可用工具，点击 **说明文档** / **AI Native 接入** / **一键接入** 获取配置指令。
2. 或手动写入本地 Agent 全局配置，URL 形如 `https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp`。

```bash
# OpenCode
opencode mcp add EnhancedSearch --url https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp --header "Authorization=Bearer YOUR_API_KEY"
# 进入后 /mcps 确认 connected

# Claude Code
claude mcp add EnhancedSearch https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp -t http -H "Authorization: Bearer YOUR_API_KEY"
# 进入后 /mcp 确认 connected

# Codex（不支持命令行设鉴权头）
codex mcp add EnhancedSearch --url https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp
```

Codex 需在 `~/.codex/config.toml` 补充：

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

环境变量：macOS/Linux `export DASHSCOPE_API_KEY=...`；PowerShell `$env:DASHSCOPE_API_KEY="..."`；CMD `set DASHSCOPE_API_KEY=...`。

AI Native 接入依赖百炼 CLI：`bl auth login --console` 登录，`bl config show` 获取 `config_file` 并读取其中 `api_key`；资源创建在默认业务空间下。

### 订阅管理

- **升级**：仅支持低档升高档，不重置订阅周期、已用 Credits 不清零；按剩余时间补缴差价，新增 Credits 按额度差折算发放，下一订阅月起按新档位月额度计量。
- **续费**：支持包月/包季/包年，可切换周期、一次续多个周期；支持手动与自动续费。续费不增加当前周期额度。
- **用量查询**：控制台 **我的订阅** 查看总额度、已用 Credits 与百分比、重置时间、消耗明细；Harness 剩余额度在 **Harness 权益** 页签查看。

## 限制与注意事项

- 仅支持华北2（北京）地域。
- **不支持退订**，**不支持降配**；如需更低档位，等到期后重新购买。
- 订阅到期后 API Key 不可用；重新购买成功后原 API Key 自动恢复，无需在工具中重新配置。
- 每月 Credits 与 Harness 免费额度均按订阅周期发放，**不结转**；用量包到期作废且不退款。
- 用量包不能抵扣 Harness 服务费用；Harness 消耗不占用 Credits。
- Lite / Essential 不含 Harness 权益；团队版不支持 Harness 权益。
- Harness 权益随订阅失效而终止；续费、升配后的发放规则以控制台展示为准。

> **注意**：原文提到 “Grok Build 原名为 Cursor，二者指同一工具”，属工具命名变更说明；查阅旧文档或社区配置示例时按同一工具处理。

## 来源文档

- [个人版](../../raw/token-plan-user-guide/token-plan-personal.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal)
- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal-overview)
- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-harness-benefits)


