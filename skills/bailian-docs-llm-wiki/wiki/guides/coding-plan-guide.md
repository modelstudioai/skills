# coding plan guide

Coding Plan 是百炼提供的固定月费编程订阅套餐，整合千问、GLM、Kimi、MiniMax 等模型，通过专用的 API Key 与 Base URL 接入主流 AI 编程工具（Claude Code、OpenCode、Qwen Code、OpenClaw、Cursor 等）。它以"请求次数"而非 Token 计量额度，成本可控，但**仅限交互式编程工具使用，禁止 API 脚本调用**。本文汇总套餐能力、关键配置参数、接入方式与常见故障排查。

## 支持的模型与套餐

当前在售套餐仅 **Pro 高级套餐（¥200/月）**，模型必须使用精确版本 ID（区分大小写、前后无空格）：

| 模型 ID | 图片理解 | 最大思维链长度（thinking_budget） |
| --- | --- | --- |
| qwen3.7-plus（推荐） | 支持 | 262,144 |
| qwen3.6-plus（推荐） | 支持 | 81,920 |
| kimi-k2.5（推荐） | 支持 | 81,920 |
| glm-5（推荐） | — | 32,768 |
| MiniMax-M2.5（推荐） | — | 默认启用，无需配置 budgetTokens |
| qwen3.5-plus | 支持 | 81,920 |

模型清单与套餐详情见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)，思维链上限见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

> **注意**：概述文档中仍保留"Lite 套餐支持所有套餐模型，与 Pro 套餐一致"的说明，但 Lite 已于 2026-03-20 停止新购、2026-04-13 停止续费与升级，属于历史信息。存量 Lite 用户可用至到期，之后需订阅 Pro。此外，"首次续费 5 折"活动已于 2026-04-01 结束，当前仅"新客首月 ¥39.90"特惠有效，实际价格以下单页为准。

## 关键参数

### API Key 与 Base URL

| 参数 | 取值 |
| --- | --- |
| API Key | `sk-sp-xxxxx`（在控制台 Coding Plan 页面获取） |
| OpenAI 兼容 Base URL | `https://coding.dashscope.aliyuncs.com/v1` |
| Anthropic 兼容 Base URL | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |

- 套餐 Key/URL 与百炼按量计费的 `sk-xxxxx` + `https://dashscope.aliyuncs.com/...` **不互通**，混用会走按量付费产生额外扣费。
- 协议需与工具匹配：Claude Code 等 Anthropic 协议工具必须用 `/apps/anthropic`，配成 `/v1` 会返回 `404 status code (no body)`。

### 额度规则（Pro）

| 维度 | 上限 | 恢复方式 |
| --- | --- | --- |
| 每 5 小时 | 6,000 次请求 | 滚动恢复，每分钟释放 5 小时前消耗的额度 |
| 每周 | 45,000 次请求 | 每周一 00:00:00（UTC+08:00）重置 |
| 每月 | 90,000 次请求 | 下一个订阅日 00:00:00（UTC+08:00）重置 |

额度按**实际模型调用次数**扣减，而非提问次数：简单任务约 5–10 次，复杂任务约 10–30+ 次，受任务难度、上下文长度和工具调用影响。用量可在控制台 Coding Plan 页面查看。

> **注意**：[Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) 对 `hour allocated quota exceeded` 的处理建议是"等待 5 小时后额度自动恢复"，而概述文档描述的是**滚动恢复**（每分钟释放 5 小时前的额度）。以概述的滚动恢复为准：无需整段等待，额度会逐步回补。

### 思考模式相关参数

| 工具 | 配置位置 | 关键参数 |
| --- | --- | --- |
| Claude Code | `/config` → `Thinking mode` | 切换为 `true`；`Ctrl + O` 查看思考过程 |
| OpenCode | `opencode.json` | `options.thinking.type = "enabled"`、`budgetTokens` |
| Qwen Code | `~/.qwen/settings.json` | `modelProviders[].generationConfig.extra_body.enable_thinking = true` |
| OpenClaw | `~/.openclaw/openclaw.json` | `reasoning: true` + `compat.thinkingFormat: "qwen"`，TUI 内 `/think high` |

OpenClaw 需 `v2026.03.02` 或更高版本，修改配置后执行 `openclaw gateway restart` 生效。

OpenCode 示例：

```json
{
  "thinking": {
    "type": "enabled",
    "budgetTokens": 1024
  }
}
```

> **注意**：报错文案 `The thinking_budget parameter must be a positive integer and not greater than 38912` 中的 38912 是示例值，并非所有模型的统一上限；实际上限按模型区分（见上表）。另外，思考模式示例输出中模型自称"由 Claude Opus 4.6 驱动"属于模型自述幻觉，不代表实际调用的模型，请以配置中的 model ID 为准。

## 使用方式

### 1. 订阅

访问 Coding Plan 购买页选择套餐。主账号可直接订阅；RAM 子账号需先由主账号在百炼**权限管理**中添加该用户并授予**管理员**权限，再进行订阅。特惠名额有限，每日 09:30（UTC+08:00）补充。

### 2. 获取并配置凭证

在控制台 Coding Plan 页面复制 `sk-sp-` 开头的 API Key，按工具所用协议填入对应 Base URL。完整流程见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。

### 3. 接入工具并开始对话

已支持的工具包括：OpenClaw、Hermes Agent、Claude Code、OpenCode、Cursor、Codex、Qwen Code、QwenPaw、Cherry Studio、Chatbox、Cline、Qoder、Kilo CLI、WorkBuddy 等。各工具的配置文件字段差异较大，请参照对应工具文档。

**OpenClaw 建议显式限制模型范围**：在 `~/.openclaw/openclaw.json` 的 `agents.defaults.models` 中声明允许使用的模型列表，否则可能出现未配置模型的调用记录并消耗额度。

## 常见报错排查

| 报错 | 原因 | 处理 |
| --- | --- | --- |
| `401 invalid access token or token expired` | 误用通用 Key / 订阅过期 / Key 复制不完整 | 换用 `sk-sp-` Key，确认订阅有效，必要时在控制台重置 Key |
| `403 invalid api-key` | 误用百炼通用 Base URL | 改为 `coding.dashscope.aliyuncs.com` 对应端点 |
| `404 status code (no body)` | Base URL 路径与协议不匹配 | Anthropic 协议用 `/apps/anthropic` |
| `model 'xxx' is not supported` | 模型不在支持列表或拼写/大小写错误 | 使用精确模型 ID |
| `400 InvalidParameter: Range of input length should be [1, xxx]` | 输入超上下文 | `/new` 新建会话、精简输入、换长上下文模型；OpenCode 配置 `limit` |
| `Request Entity Too Large`（OpenCode） | 请求体过大 | `/new` 或 `/compact`；升级 OpenCode 至 ≥ 1.2.16 |
| `Range of max_tokens should be [1, xxxx]` | `limit.output` 超模型最大输出 | 调整 `opencode.json` 中的 `limit` |
| `hour/week/month allocated quota exceeded` | 对应周期额度耗尽 | 等待恢复/重置 |
| `concurrency allocated quota exceeded` | 超出平台动态并发上限 | 稍后重试，高峰时段易触发 |
| `429 usage allocated quota exceeded` | 请求过密或短时 Token 峰值过高 | 降低频率、拆分大任务；通常约 1 小时恢复 |
| `Connection closed mid-response` | 长连接被网络/本地代理中断 | 客户端会自动重试；排查 VPN/HTTP Proxy |
| `Unable to connect to Anthropic services`（Claude Code） | 首启尝试连接 api.anthropic.com 做初始化认证 | 在 `~/.claude.json` 顶层添加 `"hasCompletedOnboarding": true` 后重启 |

Claude Code 提示 `Claude Code has switched from npm to native installer` 不影响使用，可执行 `claude install` 迁移到原生安装版本。更多排查细节见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

## 限制和注意事项

1. **不支持退款**，订阅前请确认使用场景。
2. **严禁 API 调用**：只能在编程工具中交互式使用，禁止用于自动化脚本、应用后端或任何非交互式批量调用。违规可能导致订阅暂停或 API Key 封禁。
3. **禁止账号共享**：套餐为订阅人专享，共享可能导致权益受限，也可能触发 429 限流。
4. **数据使用授权**：使用期间模型输入与生成内容将用于服务改进与模型优化；停止使用可终止后续授权，但不追溯已授权数据（服务协议第 5.2 条）。
5. **并发上限动态调整**，无固定承诺值，高峰时段可能限流。
6. **地域**：不限制使用地域，海外用户可正常使用。

> **注意**：FAQ 中"海外用户如遇网络延迟或账号问题可选择使用 Model Studio Coding Plan"的链接实际指回本文所述的 Coding Plan 概述页，未给出独立的国际站接入说明，该指引目前无法据此落地，建议以控制台购买页实际可选项为准。

## 来源文档

- [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)
- [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)


