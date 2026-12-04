# token plan personal

Token Plan 个人版是百炼面向个人开发者的订阅制套餐，按月发放 Credits 用于模型调用，并适配主流 AI 编程工具。套餐分 Lite、Essential、Standard、Pro 四档，其中 Standard 与 Pro 额外附赠 Harness 权益（AgentStudio 工具的免费额度与后付费折扣）。本文汇总套餐档位、支持的模型、关键参数、接入方式与使用限制，详细内容参见 [个人版](../../raw/token-plan-user-guide/token-plan-personal.md) 及其子文档。

## 套餐档位与定价

| 项目 | Lite | Essential | Standard | Pro |
| --- | --- | --- | --- | --- |
| 目录价 | 39 元/月 | 79 元/月 | 139 元/月 | 312 元/月 |
| 新用户限时价 | 19.5 元/月 | 39.5 元/月 | — | — |
| 每月限额 | 20,000 Credits | 45,000 Credits | 80,000 Credits | 200,000 Credits |
| 并发 Agent | 1-2 个 | 2-3 个 | 3-4 个 | 6-8 个 |
| Harness 权益 | 无 | 无 | 有 | 有 |

- **新用户限时价**：有效期至 2026-11-30 23:59:59（UTC+8），仅同一用户下全部账号均未购买过个人版时可享受。
- **用量包**：100 元/个/月，含 20,000 Credits；需先有有效套餐，最多同时持有 5 个；有效期 1 个月，到期作废，不支持退款；不计入套餐月额度。
- **额度调整**：2026-11-09 20:00:00（UTC+8）起四档额度上调，Pro 目录价及官网折扣价下调。存量订阅在当前周期内按新额度补齐（已用额度不变），Pro 新价格于下一订阅周期生效。

> **注意**：上表为原始文档快照中的数值，额度与价格存在时间性调整（见额度调整公告），实际以控制台订阅页展示为准。完整规则见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。

## 支持的模型

模型调用消耗 Credits，通过 Token Plan 专属 API Key（`sk-sp-xxx`）接入。

| 系列 | 模型 ID | 能力 |
| --- | --- | --- |
| 千问 | `auto` | 智能路由，按请求内容自动匹配底层模型 |
| 千问 | `qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-plus`、`qwen3.6-flash` | 推理、视觉理解、文本生成 |
| 千问 | `qwen3.7-max` | 推理、文本生成 |
| 千问 | `qwen-image-3.0-pro` | 图片生成 |
| 千问 | `qwen-audio-3.0-tts-plus` / `-realtime-plus` / `-asr-flash` | 语音合成 / 实时语音对话 / 语音识别 |
| 万相 | `wan2.7-image`、`wan2.7-image-pro` | 图片生成 |
| 万相 | `wan3.0-video` | 视频生成 |
| DeepSeek | `deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017` | 推理、视觉理解、文本生成 |
| DeepSeek | `deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731` | 推理、文本生成 |
| 智谱 AI | `glm-5.4` | 推理、视觉理解、文本生成 |
| 智谱 AI | `glm-5.3`、`glm-5.2` | 推理、文本生成 |
| HappyHorse | `happyhorse-1.1-i2v` / `-t2v` / `-r2v` | 视频生成 |
| 领域模型 | `decision-model` | 文本生成、视觉理解（消耗 Credits） |
| 领域模型 | `decision-model-preview` | 文本生成（限时免费，即将下线） |

### 关键参数与计费规则

- `auto` 模型**不支持** `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）、`thinking_budget`（OpenAI 兼容）。
- **夜间折扣**：每晚 22:00 – 次日 08:00，`qwen3.8-max`、`qwen3.8-flash` 享 4 折；`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017` 享 5 折。
- **模型内置工具**：通过 Responses API 调用模型时自动触发，按 Credits 抵扣，无需单独接入。包括 `web_search`（联网搜索）、`web_search_image`（文搜图）、`image_search`（图搜图）、`web_extractor`（网页抓取）、`code_interpreter`（代码解释器）。

> **注意**：`qwen4-max-preview` 已下线。原模型 ID 仍可调用但自动路由至 `qwen4-max`，按 `qwen4-max` 标准价计费（预览期限时折扣不再适用，费用可能上升），建议直接更新配置中的模型 ID。另据 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)，`decision-model-preview` 处于"限时免费 + 即将下线"状态，不宜用于生产依赖。

## Harness 权益（Standard / Pro）

Harness 权益覆盖 AgentStudio 工具，**独立计量，不占用套餐 Credits 或用量包**。Lite、Essential 及团队版均不包含。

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
| 视频生成、知识库 RAG、记忆库 Memory、托管智能体、云沙箱 | 无免费额度 | 无免费额度 |

无免费额度的工具仍享 **88 折后付费**。抵扣顺序：服务自身免费额度 → Token Plan 附赠权益额度 → 折后按量计费。

### API Key 区分

| 用途 | Key 格式 | 计费方式 |
| --- | --- | --- |
| 模型调用 | `sk-sp-xxx`（Token Plan 专属） | 抵扣 Credits |
| Harness 工具（MCP 服务） | `sk-xxx`（百炼标准 API Key） | 计入 Harness 权益额度与折扣 |

两者不可混用。系统自动识别账号下的 Token Plan 订阅并应用附赠权益，无需切换凭证。

### 升级后额度计算

```text
剩余权益额度 =（原档位总次数 − 已用次数）+（新档位总次数 − 原档位总次数）× 剩余天数 ÷ 30
```

向上取整。示例：Standard 每月 100 次已用 20 次，升至 Pro（500 次），剩余 10 天 → `(100−20) + (500−100)×10÷30 ≈ 214 次`。详见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

## 使用方式

### 前提条件

1. 已订阅个人版套餐（Harness 工具需 Standard 或 Pro）。
2. 已在 AI 编程工具（Claude Code、Qwen Code、Codex、OpenCode 等）中完成接入并能正常对话。
3. 调用 Harness 工具需获取百炼 API Key（`sk-xxx`）。

### 接入 Harness 工具

在控制台 **我的订阅 > Harness 权益** 页签查看可用工具，点击 **一键接入 / AI Native 接入** 复制配置指令，或手动写入 MCP 配置。所有服务类型为 HTTP Streamable，请求头 `Authorization: Bearer ${DASHSCOPE_API_KEY}`。

以联网搜索增强版为例，URL 为 `https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp`：

```bash
# Claude Code
claude mcp add EnhancedSearch https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp \
  -t http -H "Authorization: Bearer YOUR_API_KEY"
# 进入后执行 /mcp 确认状态为 connected

# OpenCode
opencode mcp add EnhancedSearch --url https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp \
  --header "Authorization=Bearer YOUR_API_KEY"
# 进入后执行 /mcps 确认状态

# Codex（不支持命令行设鉴权头，需改配置文件）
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

环境变量 `DASHSCOPE_API_KEY` 设置方式：macOS/Linux `export DASHSCOPE_API_KEY=YOUR_API_KEY`；PowerShell `$env:DASHSCOPE_API_KEY="YOUR_API_KEY"`；CMD `set DASHSCOPE_API_KEY=YOUR_API_KEY`。

AI Native 接入需先安装百炼 CLI 并执行 `bl auth login --console`，通过 `bl config show` 获取配置文件中的 `api_key`；资源创建在默认业务空间下。其他工具的 MCP 地址同样在 Harness 权益页签的工具卡片获取，配置方式一致。

### 订阅管理

- **升级**：支持低档位升高档位，不重置订阅周期、已用 Credits 不清零；按剩余时间补缴差价，当前周期按额度差折算发放新增 Credits，下一订阅月起按新档位计量。
- **续费**：支持包月/包季/包年，可切换续费周期或一次续费多个周期；支持手动与自动续费。续费不增加当前周期额度。
- **到期**：API Key 变为不可用；重新购买成功后原 Key 恢复可用，无需在工具中重新配置。

## 限制和注意事项

- **地域**：仅支持华北2（北京）。
- **退订与降配**：不支持自助退订，不支持降配；如需更低档位，待订阅到期后重新购买。Harness 权益随订阅失效而终止。
- **额度刷新**：Credits 与 Harness 免费额度均按订阅周期发放，未用完不结转。
- **核算隔离**：Harness 权益与模型 Credits 互不抵扣；用量包仅补充模型 Credits，不能抵扣 Harness 费用。
- **额度查询**：控制台 **我的订阅** 页面查看总额度、已用 Credits、重置时间；切换 **Harness 权益** 页签查看各工具剩余次数与到期时间，点击"查看明细"获取折后单价。
- **活动变更**：限时价、夜间折扣、免费模型等活动内容与有效期可能调整，以控制台页面或阿里云通知为准。

## 来源文档

- [个人版](../../raw/token-plan-user-guide/token-plan-personal.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal)
- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-harness-benefits)
- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal-overview)



