# token plan personal

Token Plan 个人版是百炼面向个人开发者的订阅制套餐，按月发放 Credits 额度，用于抵扣千问、万相、DeepSeek、智谱等模型的调用消耗，并适配主流 AI 编程工具与 Agent 客户端。套餐分 Lite / Essential / Standard / Pro 四档，其中 Standard 与 Pro 额外附赠 Harness 权益（AgentStudio 工具的每月免费额度与后付费折扣），与模型 Credits 独立核算。本文汇总套餐档位、支持模型、关键参数、接入方式与使用限制，详见 [个人版](../../raw/token-plan-user-guide/token-plan-personal.md) 及其子文档。

## 套餐档位与额度

| 项目 | Lite | Essential | Standard | Pro |
| --- | --- | --- | --- | --- |
| 定价 | 39 元/月（新用户限时 19.5 元/月） | 79 元/月（新用户限时 39.5 元/月） | 139 元/月 | 312 元/月 |
| 每月限额 | 20,000 Credits | 45,000 Credits | 80,000 Credits | 200,000 Credits |
| 并发 Agent | 1–2 个 | 2–3 个 | 3–4 个 | 6–8 个 |
| Harness 权益 | 无 | 见下方注意 | 有 | 有 |

- **额度周期**：按订阅月计算，非自然月。
- **用量包**：100 元/个/月，每个含 20,000 Credits；须先有有效套餐，最多同时持有 5 个；有效期 1 个月，到期未用作废、不退款；仅补充模型 Credits，不能抵扣 Harness 费用。
- **新用户限时价**：有效期至 2027-01-01 00:00:00（UTC+8），要求同一用户下全部账号均未购买过个人版。
- **额度调整**：2026-11-09 20:00:00（UTC+8）起四档额度上调，Pro 目录价与官网折扣价下调；存量订阅当前周期按新额度补齐，已用额度不变，Pro 新价格下一周期生效。

> **注意**：[个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) 的档位表将「赠送 Harness 权益」列在 Essential 档，而 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) 明确说明「Lite 与 Essential 套餐不包含 Harness 权益」。以 Harness 权益文档及控制台订阅页展示为准，购买前请在控制台确认。

完整定价与规则见 [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md)。

## 支持的模型与能力

### 模型清单（Model ID）

| 系列 | 模型 ID | 能力 |
| --- | --- | --- |
| 千问 | `auto` | 智能路由，按请求内容自动匹配底层模型 |
| 千问 | `qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-plus`、`qwen3.6-flash` | 推理、视觉理解、文本生成 |
| 千问 | `qwen3.7-max` | 推理、文本生成 |
| 千问 | `qwen-image-3.0-pro` / `qwen-audio-3.0-tts-plus` / `qwen-audio-3.0-realtime-plus` / `qwen-audio-3.0-asr-flash` | 图片生成 / 语音合成 / 实时语音对话 / 语音识别 |
| 万相 | `wan2.7-image`、`wan2.7-image-pro`、`wan3.0-video` | 图片生成、视频生成 |
| DeepSeek | `deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017` | 推理、视觉理解、文本生成 |
| DeepSeek | `deepseek-v4-pro`、`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731` | 推理、文本生成 |
| 智谱 AI | `glm-5.4` | 推理、视觉理解、文本生成 |
| 智谱 AI | `glm-5.3`、`glm-5.2` | 推理、文本生成 |
| HappyHorse | `happyhorse-1.1-i2v`、`happyhorse-1.1-t2v`、`happyhorse-1.1-r2v` | 视频生成 |
| HappyWan | `happywan` | 视频生成 |
| 领域模型 | `decision-model`（消耗 Credits）、`decision-model-preview`（限时免费，即将下线） | 文本生成、视觉理解 |

**计费提示**

- 限时夜间折扣：每晚 22:00–次日 08:00，`qwen3.8-max`、`qwen3.8-flash` 享 4 折；`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017` 享 5 折。
- `qwen4-max-preview` 已下线：原 ID 仍可调用，但自动路由至 `qwen4-max`，按 `qwen4-max` 标准价计费与统计，预览期折扣失效。建议直接改配置为 `qwen4-max`。

> **注意**：`decision-model-preview` 在权益文档中标注为「限时免费」，同时已列入即将下线公告；新项目请直接使用 `decision-model`（消耗 Credits），避免下线后调用中断。

### 模型内置工具

模型自带能力，通过 Responses API 调用模型时自动触发，**按 Credits 抵扣，无需单独接入**：

| 能力 | 工具名 |
| --- | --- |
| 联网搜索 | `web_search` |
| 文搜图 | `web_search_image` |
| 图搜图 | `image_search` |
| 网页抓取 | `web_extractor` |
| 代码解释器 | `code_interpreter` |

> **注意**：模型内置工具（走 Credits）与 Harness 权益工具（走独立权益额度）是两套计量体系，名称相近但不可混淆，例如 `web_search` 与 Harness 的「联网搜索增强版」。

## Harness 权益（Standard / Pro）

覆盖 AgentStudio 工具的每月免费额度与后付费 88 折，独立计量，不占用套餐 Credits 与用量包。团队版不支持 Harness 权益。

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
| 视频生成、知识库 RAG、记忆库 Memory、托管智能体 Managed Agent、云沙箱 Harness Agent | 无免费额度 | 无免费额度 |

无免费额度的工具仍享 88 折后付费；额度与折扣以控制台订阅页为准。

### 抵扣顺序

1. 服务自身的免费额度（试用/新用户额度）；
2. Token Plan 附赠的 Harness 权益额度；
3. 额度用尽后，按原目录价 88 折走按量账单。

### 升级后的额度折算

```text
剩余权益额度 =（原档位总次数 − 已用次数）+（新档位总次数 − 原档位总次数）× 剩余天数 ÷ 30
```

向上取整。示例：Standard 100 次已用 20 次，升 Pro（500 次），剩余 10 天 → (100−20) + (500−100)×10÷30 ≈ 214 次。

详见 [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md)。

## 关键参数与凭证

| 项目 | 模型调用 | Harness 工具调用 |
| --- | --- | --- |
| API Key 格式 | `sk-sp-xxx`（Token Plan 专属） | `sk-xxx`（百炼标准 API Key） |
| Base URL | Token Plan 专属地址 | 百炼标准 Base URL |
| 计量方式 | 抵扣套餐 Credits / 用量包 | 抵扣 Harness 权益额度，超出按 88 折按量计费 |

- 两类 Key **不可混用**；Harness 服务无需切换到专属凭证，系统自动识别账号下的 Token Plan 订阅并应用权益。
- MCP 服务公共参数：类型 `HTTP Streamable`，请求头 `Authorization: Bearer ${DASHSCOPE_API_KEY}`。
- 联网搜索增强版 MCP URL：`https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp`；其他工具 URL 在控制台 **我的订阅 > Harness 权益** 工具卡片获取。
- `auto` 模型不支持 `tool_choice`、`thinking.budget_tokens`（Anthropic 兼容）、`thinking_budget`（OpenAI 兼容）。

## 使用方式

### 1. 订阅与查看额度

在百炼控制台 **我的订阅** 页面购买套餐，查看总额度、已用 Credits 及百分比、重置时间与消耗明细；切换到 **Harness 权益** 页签查看各工具剩余次数、发放状态与到期时间，点击「查看明细」可看折后单价。

### 2. 接入 Harness 工具

前提：已订阅 Standard 或 Pro；已在 AI 编程工具中完成接入配置并能正常对话；已获取百炼 API Key（`sk-xxx`）。

**方式 A：AI Native 一键接入**（支持 Qoder、QwenWork、Claude Code、Codex）
在控制台 Harness 权益页签点击「一键接入」，复制配置指令发给本地 Agent。指令核心步骤：

1. 安装百炼 CLI（`https://bailian.aliyun.com/cli/install.md`）；
2. `bl auth login --console` 登录；
3. `bl config show` 获取 `config_file` 路径并读取其中 `api_key`；
4. 将 MCP 服务器配置写入本地全局配置，直接经 MCP 协议调用，不经 bailian-cli 中转。

资源将创建在默认业务空间下。

**方式 B：手动配置 MCP**

OpenCode：

```bash
opencode mcp add EnhancedSearch --url https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp --header "Authorization=Bearer YOUR_API_KEY"
```

进入后执行 `/mcps` 确认状态为 `connected`。

Claude Code：

```bash
claude mcp add EnhancedSearch https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp -t http -H "Authorization: Bearer YOUR_API_KEY"
```

进入后执行 `/mcp` 确认状态为 `connected`。

Codex（不支持命令行设鉴权头，需改配置文件）：

```bash
codex mcp add EnhancedSearch --url https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp
```

`~/.codex/config.toml`：

```toml
[mcp_servers.EnhancedSearch]
url = "https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp"
bearer_token_env_var = "DASHSCOPE_API_KEY"
```

Qwen Code，在 `~/.qwen/settings.json` 的 `mcpServers` 中添加：

```json
"EnhancedSearch": {
  "httpUrl": "https://dashscope.aliyuncs.com/api/v1/mcps/EnhancedSearch/mcp",
  "headers": { "Authorization": "Bearer YOUR_API_KEY" }
}
```

环境变量设置：macOS/Linux `export DASHSCOPE_API_KEY=YOUR_API_KEY`；Windows PowerShell `$env:DASHSCOPE_API_KEY="YOUR_API_KEY"`（引用同名变量）；Windows CMD `set DASHSCOPE_API_KEY=YOUR_API_KEY`。

各工具支持 MCP、CLI、API、SDK 等接入方式，具体以控制台工具卡片标注为准。

## 订阅管理

- **升级**：仅支持低档位升更高档位。不重置订阅周期，已用 Credits 不清零；按剩余时间补缴差价，当前周期按额度差折算发放新增 Credits，下一订阅月起按新档位月额度计量。Harness 权益按上文公式折算。
- **续费**：支持包月、包季、包年；可切换续费周期或一次续费多个周期；支持手动续费与自动续费。续费不增加当前周期额度。
- **降配**：不支持，需到期后重新购买低档位。
- **退订**：个人版暂不支持自助退订。
- **到期**：订阅到期后 API Key 不可用；重新购买成功后原 API Key 自动恢复，无需在工具中重新配置。

## 限制与注意事项

- **地域**：仅支持华北2（北京）。
- **并发**：按档位限制并发 Agent 数（1–2 / 2–3 / 3–4 / 6–8）。
- **额度不结转**：Harness 每月免费额度按订阅周期发放，未用完不结转；用量包到期未使用同样作废且不退款。
- **计量隔离**：Harness 权益不从 Credits 或用量包抵扣；用量包也不能抵扣 Harness 费用。
- **权益终止**：Harness 权益随订阅失效而终止；续费、升配后的发放规则以控制台展示为准。
- **价格与活动**：限时价、夜间折扣、免费预览模型等运营活动可能变更，以控制台页面与阿里云官方通知为准。
- **工具命名**：Grok Build 原名 Cursor，二者指同一工具。

## 来源文档

- [个人版](../../raw/token-plan-user-guide/token-plan-personal.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal)
- [Harness 权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-harness-benefits.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-harness-benefits)
- [个人版订阅与权益](../../raw/token-plan-user-guide/token-plan-personal/token-plan-personal-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-personal-overview)


