# coding plan guide

Coding Plan 是阿里云百炼提供的固定月费编程模型订阅套餐，整合千问、GLM、Kimi、MiniMax 等模型，通过专用的套餐 API Key 与 Base URL 接入 Claude Code、OpenCode、Qwen Code、OpenClaw 等主流 AI 编程工具。它与百炼按量计费体系完全隔离，额度按"模型调用次数"计量，仅允许在交互式编程工具中使用。本文汇总模型支持、关键配置参数、接入流程与额度/合规限制，便于开发者快速排查配置问题。

## 支持的模型与功能

套餐仅支持下列**精确版本**的模型 ID（区分大小写、前后不能有空格），传入其他模型会返回 `model 'xxx' is not supported`。

| 模型 ID | 图片理解 | 最大思维链长度（thinking_budget） |
| --- | --- | --- |
| qwen3.7-plus（推荐） | 支持 | 262,144 |
| qwen3.6-plus（推荐） | 支持 | 81,920 |
| qwen3.5-plus | 支持 | 81,920 |
| kimi-k2.5（推荐） | 支持 | 81,920 |
| glm-5（推荐） | — | 32,768 |
| MiniMax-M2.5（推荐） | — | 默认启用思考，无需配置 budgetTokens |

模型清单与套餐权益见 [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md)；思维链上限取自 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

支持思考模式的模型多数默认开启思考，可在客户端侧显式控制（见下文"思考模式开关"）。

> **注意**：FAQ 中报错文案示例为 `thinking_budget ... not greater than 38912`，但同文给出的各模型上限均高于该值。实际上限以模型为准，报错中的数值来自当次请求所用模型/配置，不要直接把 38912 当作通用上限。

## 关键参数

### API Key 与 Base URL

| 项 | 值 |
| --- | --- |
| API Key | `sk-sp-xxxxx`，在 [Coding Plan 控制台页面](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan) 获取/重置 |
| OpenAI 兼容 Base URL | `https://coding.dashscope.aliyuncs.com/v1` |
| Anthropic 兼容 Base URL | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |

- 两者必须成对使用：Claude Code 等 Anthropic 协议工具用 `/apps/anthropic`，OpenAI 协议工具用 `/v1`。路径错配会得到 `404 status code (no body)`。
- 套餐 Key/Base URL 与百炼通用 `sk-xxxxx` + `dashscope.aliyuncs.com` **不互通**，混用会导致按量计费扣费或 401/403。

### 客户端侧常用参数

- `opencode.json`
  - `options.thinking.budgetTokens`：最大思考 Token 数，不得超过模型上限。
  - `limit.output`：对应 `max_tokens`，超限报 `Range of max_tokens should be [1, xxxx]`。
  - `limit`（上下文）：用于限制上下文长度，避免输入超限。
- `~/.qwen/settings.json`：在 `modelProviders.openai[].generationConfig.extra_body.enable_thinking` 设为 `true`；`envKey` 指向存放 `sk-sp-` Key 的环境变量（如 `BAILIAN_CODING_PLAN_API_KEY`）。
- `~/.openclaw/openclaw.json`：模型项设置 `reasoning: true` 与 `compat.thinkingFormat: "qwen"`；配置 `agents.defaults.models` 限定可用模型范围，否则会出现未配置模型的调用记录。
- `~/.claude.json`：顶层添加 `"hasCompletedOnboarding": true`，绕过首启动连接 `api.anthropic.com` 的初始化认证失败。

## 使用方式

### 接入流程

1. **订阅**：在 [购买页](https://common-buy.aliyun.com/coding-plan) 选择套餐。主账号可直接订阅；RAM 子账号需先由主账号在百炼"权限管理"中添加用户并授予**管理员**权限。
2. **取凭证**：在 Coding Plan 控制台页面复制 `sk-sp-` 开头的 API Key，并按工具协议选择 Base URL。
3. **配置工具**：支持 Claude Code、OpenCode、Qwen Code、OpenClaw、Codex、Cline、Qoder、Cherry Studio、Kilo CLI 等，具体配置见各工具文档。
4. **开始对话**：在工具中直接发起编程任务，用量在控制台 Coding Plan 页面查看。

### 思考模式开关

| 工具 | 操作 |
| --- | --- |
| Claude Code | `/config` → `Thinking mode` 用 `Enter` 切为 `true`；`Ctrl + O` 查看思考过程 |
| OpenCode | `options` 中配置 `{"thinking": {"type": "enabled", "budgetTokens": 1024}}` |
| Qwen Code | `settings.json` 中 `extra_body.enable_thinking = true` |
| OpenClaw | 需 `v2026.03.02`+；TUI 内 `/think high` 选级别，配置文件加 `reasoning`/`compat`，再 `openclaw gateway restart` |

### 常见报错速查

| 报错 | 定位方向 |
| --- | --- |
| `401 invalid access token or token expired` | 误用通用 Key、订阅过期、Key 复制不完整；必要时在控制台重置 Key |
| `403 invalid api-key` | 误用百炼通用 Base URL |
| `404 status code (no body)` | Base URL 路径与协议不匹配 |
| `model 'xxx' is not supported` | 模型 ID 拼写/大小写/空格错误，或不在支持列表 |
| `400 Range of input length should be [1, xxx]` | 新建会话、精简输入、换长上下文模型、配置 `limit` |
| `Request Entity Too Large`（OpenCode） | `/new` 或 `/compact`；升级 OpenCode ≥ 1.2.16 |
| `Connection closed mid-response` | 长连接被网络波动或本地代理中断，客户端会自动重试（attempt x/10） |
| `hour/week/month allocated quota exceeded` | 对应周期额度耗尽 |
| `concurrency allocated quota exceeded` | 平台按负载动态调整并发上限，稍后重试 |
| `429 usage allocated quota exceeded` | 短时请求过密或 Token 峰值过高，拆分大任务、降低频率 |

完整排查步骤（含 Claude Code 原生安装迁移、海外访问等）见 [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md)。

## 额度与限制

### Pro 高级套餐（¥200/月）

- 每 5 小时 6,000 次请求；每周 45,000 次；每月 90,000 次。
- 额度按**实际模型调用次数**扣减，而非提问次数：简单任务约 5–10 次，复杂任务约 10–30+ 次。
- 恢复规则：
  - 5 小时额度**滚动恢复**，每分钟释放 5 小时前消耗的额度（10:00 用 100 次 → 15:00 恢复 100 次）。
  - 周额度：每周一 00:00:00（UTC+8）重置。
  - 月额度：下一个订阅日 00:00:00（UTC+8）重置。

> **注意**：FAQ 对 `hour allocated quota exceeded` 的处理建议为"等待 5 小时后额度自动恢复"，而概述明确为按分钟滚动恢复。以概述的滚动恢复为准：无需整段等待 5 小时，早期消耗会逐步释放。

### 合规与使用限制

1. **禁止 API 调用**：仅限交互式编程工具使用，禁止用于自动化脚本、应用后端、非交互式批量调用；违规可能导致订阅暂停或 API Key 封禁。
2. **不支持退款**。
3. **数据使用授权**：使用期间模型输入与生成内容将用于服务改进与模型优化；停止使用可终止后续授权，但不追溯已授权数据（服务协议第 5.2 条）。
4. **禁止账号共享**：套餐为订阅人专享，共享可能导致权益受限，也可能触发异常限流。
5. 不限制使用地域，海外可正常访问；若遇网络延迟可考虑 Model Studio Coding Plan。

### 版本与价格变更

> **注意**：Lite 基础套餐已于 2026-03-20 00:00（UTC+8）停止新购，2026-04-13 18:00（UTC+8）停止续费与升级；已购用户可用至到期，之后需转 Pro。Lite 在有效期内支持全部套餐模型，与 Pro 一致。另，"首次续费 5 折"活动已于 2026-04-01 结束，续费价格以下单页为准。新客首月特惠（如 ¥39.90）与限量抢购名额同样以下单页为准。

> **注意**：目录页 [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) 仅为索引（指向概述与 FAQ），标题中的"旧版"指文档目录结构，不代表套餐已下线；具体权益请以概述页与控制台为准。

## 来源文档

- [Coding Plan 常见问题](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-faq)
- [Coding Plan（旧版）](../../raw/token-plan-user-guide/coding-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan-guide)
- [Coding Plan概述](../../raw/token-plan-user-guide/coding-plan-guide/coding-plan.md) · [官网](https://help.aliyun.com/zh/model-studio/coding-plan)


