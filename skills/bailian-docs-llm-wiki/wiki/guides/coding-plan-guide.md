# coding plan guide

Coding Plan 是阿里云百炼面向 AI 编程场景推出的固定月费订阅套餐，整合千问、GLM、Kimi、MiniMax 等模型，并兼容 Claude Code、OpenCode、Qwen Code 等主流编程工具。它与百炼按量计费体系完全隔离，需使用专用的 API Key（`sk-sp-` 前缀）和专用 Base URL（`coding.dashscope.aliyuncs.com`）才能正确抵扣套餐额度。本页汇总套餐规格、关键配置参数、接入方式与常见限制，供开发者快速接入与排障。

## 支持的模型与套餐

当前在售套餐为 **Pro 高级套餐**，¥200/月，仅支持下列**精确版本**的模型 ID（区分大小写、前后不得有空格）：

| 模型 ID | 说明 |
| --- | --- |
| `qwen3.7-plus` | 推荐，支持图片理解 |
| `qwen3.6-plus` | 推荐，支持图片理解 |
| `kimi-k2.5` | 推荐，支持图片理解 |
| `glm-5` | 推荐 |
| `MiniMax-M2.5` | 推荐 |
| `qwen3.5-plus` | 更多模型，支持图片理解 |

用量限制（Pro）：

- 每 5 小时 **6,000** 次请求
- 每周 **45,000** 次请求
- 每月 **90,000** 次请求

额度按**实际模型调用次数**扣除，而非提问次数：简单任务约 5–10 次，复杂任务约 10–30+ 次，受任务难度、上下文长度与工具调用影响。用量可在控制台 Coding Plan 页面查看。

> **注意**：Lite 基础套餐已于 2026-03-20 00:00（UTC+8）停止新购，2026-04-13 18:00（UTC+8）停止续费与升级；已购用户可用至到期，之后需转 Pro。另外，"首次续费 5 折"活动已于 2026-04-01 结束，续费价格以下单页为准。详见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)。

## 关键参数

### 接入凭证

| 参数 | 取值 |
| --- | --- |
| API Key | `sk-sp-xxxxx`（控制台 Coding Plan 页面获取） |
| OpenAI 兼容 Base URL | `https://coding.dashscope.aliyuncs.com/v1` |
| Anthropic 兼容 Base URL | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |

两个端点按工具协议选择：Claude Code 等 Anthropic 协议工具必须用 `/apps/anthropic`，OpenAI 协议工具用 `/v1`。

### 思考模式与 Token 上限

各模型最大思维链长度（OpenCode `options.thinking.budgetTokens`）：

| 模型 | 最大 thinking_budget |
| --- | --- |
| qwen3.7-plus | 262,144 |
| qwen3.6-plus | 81,920 |
| qwen3.5-plus | 81,920 |
| kimi-k2.5 | 81,920 |
| glm-5 | 32,768 |
| MiniMax-M2.5 | 默认启用，无需配置 `budgetTokens` |

> **注意**：报错文案中出现的 `not greater than 38912` 是具体请求上下文下的动态上限，与上表的模型理论上限不一致；实际配置应以上表为参考，并结合报错返回的数值调整。相关说明见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

其他关键参数：

- `limit.output`（OpenCode）：不得超过模型 `max_tokens`，否则报 `Range of max_tokens should be [1, xxxx]`。
- `limit`（OpenCode）：限制上下文长度，规避输入超限。
- `enable_thinking`（Qwen Code，置于 `generationConfig.extra_body`）：开启思考。
- `reasoning: true` + `compat.thinkingFormat: "qwen"`（OpenClaw 模型配置）：开启思考。

## 使用方式

### 1. 订阅与授权

在 Coding Plan 购买页选择套餐下单。主账号可直接订阅；RAM 子账号需由主账号在百炼**权限管理**中添加该用户并授予**管理员**权限后再订阅。

### 2. 配置工具

获取 `sk-sp-` API Key 与对应协议 Base URL，写入工具配置。以 Qwen Code（`~/.qwen/settings.json`）为例：

```json
{
  "env": { "BAILIAN_CODING_PLAN_API_KEY": "sk-sp-xxx" },
  "modelProviders": {
    "openai": [{
      "id": "qwen3.6-plus",
      "baseUrl": "https://coding.dashscope.aliyuncs.com/v1",
      "envKey": "BAILIAN_CODING_PLAN_API_KEY",
      "generationConfig": { "extra_body": { "enable_thinking": true } }
    }]
  },
  "security": { "auth": { "selectedType": "openai" } },
  "model": { "name": "qwen3.6-plus" }
}
```

OpenCode 开启思考：

```json
{ "thinking": { "type": "enabled", "budgetTokens": 1024 } }
```

Claude Code：`/config` → `Thinking mode` 切为 `true`，`Ctrl + O` 查看思考过程。
OpenClaw：需 `v2026.03.02` 及以上版本，TUI 中 `/think high` 选择级别，配置文件加 `reasoning`/`compat` 后执行 `openclaw gateway restart`。

### 3. 支持的工具

Claude Code、OpenCode、Qwen Code、Codex、Cline、Qoder、Kilo CLI、OpenClaw、Hermes Agent、QwenPaw、Cherry Studio、Chatbox、WorkBuddy 等，完整清单与各自配置见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) 的"接入 AI 工具"章节。

## 额度恢复与限流

| 额度类型 | 恢复规则 |
| --- | --- |
| 每 5 小时 | 滚动恢复，每分钟释放 5 小时前的用量（10:00 用 100 次 → 15:00 恢复 100 次） |
| 每周 | 每周一 00:00:00（UTC+8）重置 |
| 每月 | 下一个订阅日 00:00:00（UTC+8）重置 |
| 并发 | 平台按整体负载动态分配，超限稍后重试 |

## 常见报错速查

| 报错 | 原因与处理 |
| --- | --- |
| `401 invalid access token or token expired` | 误用通用 `sk-xxx` Key、订阅过期、Key 复制不全；必要时在控制台重置 Key |
| `403 invalid api-key` | 误用百炼通用 Base URL，改用 `coding.dashscope.aliyuncs.com` 端点 |
| `404 status code (no body)` | Base URL 路径与协议不匹配（如 Claude Code 配了 `/v1`） |
| `model 'xxx' is not supported` | 模型 ID 拼写/大小写错误或不在支持列表 |
| `400 Range of input length should be [1, xxx]` | 输入超限：新建会话、精简输入、换长上下文模型或配置 `limit` |
| `Request Entity Too Large`（OpenCode） | `/new` 或 `/compact`；升级 OpenCode 至 ≥ 1.2.16 |
| `hour/week/month allocated quota exceeded` | 对应周期额度耗尽，按上表等待恢复 |
| `429 usage allocated quota exceeded` | 请求过密或短时 Token 峰值过高；降频、拆分大任务，通常 1 小时恢复 |
| `Connection closed mid-response` | 长连接被网络波动或本地代理中断；客户端会自动重试，排查 VPN/Proxy |
| Claude Code `Failed to connect to api.anthropic.com` | 首启初始化认证受限；在 `~/.claude.json` 顶层加 `"hasCompletedOnboarding": true` 后重启 |

更多排查细节见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

## 限制和注意事项

1. **不支持退款**，订阅前请确认需求。
2. **严禁 API 直调**：仅限在交互式编程工具中使用，禁止用于自动化脚本、应用后端或批量非交互调用；违规可能导致订阅暂停或 API Key 封禁。
3. **禁止账号共享**：套餐为订阅人专享，共享会限制权益，也是 `429` 限流的常见诱因。
4. **数据使用授权**：使用期间模型输入与生成内容将用于服务改进与模型优化；停用可终止后续授权，但不追溯已授权数据（服务协议第 5.2 条）。
5. **凭证不可混用**：套餐 Key/Base URL 与按量计费的 `sk-xxxxx` + `dashscope.aliyuncs.com` 不互通，混用会走按量付费产生额外扣费（表现为"已购套餐仍欠费"）。
6. **地域**：不限制使用地域，海外用户可正常使用，网络问题优先排查本地代理。
7. **OpenClaw 模型范围**：未配置 `agents.defaults.models` 时可能调用到未配置的模型，建议在 `~/.openclaw/openclaw.json` 中显式限定。

> **注意**：[Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) 仅为目录索引页，不含实质内容，且其中"旧版"命名与现行文档结构存在歧义；实际规格与配置请以上述两篇正文文档为准。此外该 FAQ 中"海外用户"条目回链至同一篇概述文档，属无效跳转，可忽略。

## 来源文档

- [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan)
- [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-faq)
- [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-guide)


