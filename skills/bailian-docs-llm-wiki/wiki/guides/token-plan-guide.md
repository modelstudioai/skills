# token plan guide

Token Plan 是阿里云百炼的 AI 模型订阅服务，以 Credits 作为统一计量单位，供开发者在兼容的编程工具和智能体工具中交互式调用模型。它分为个人版（按套餐档位订阅）和团队版（按坐席订阅），两者独立计费、额度不共享。本文汇总接入方式、关键参数、Credits 计费规则以及使用限制，便于快速上手和排障。

## 支持的模型与功能

根据 [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md)，Token Plan 支持千问、万相、DeepSeek、月之暗面、智谱 AI、MiniMax、HappyHorse、决策模型等，**个人版与团队版的模型范围不同**，需分别查阅对应版本的支持列表。协议层面兼容 OpenAI 与 Anthropic，任何支持自定义 Base URL 和 API Key 的工具均可接入。

可接入的工具包括：Qoder、Claude Code、Codex、Qwen Code、OpenClaw、Hermes Agent、Trae、DeepSeek Harness、WorkBuddy，以及其他工具的通用接入方式。

功能扩展分两类：

- **模型内置工具**：联网搜索、文搜图、图搜图、网页抓取、代码解释器，通过 Responses API 自动触发，按 Credits 抵扣。
- **多模态能力**：图像生成、视频生成、语音合成/识别、实时语音对话等原生文本协议之外的能力，需通过工具的 Skill、Slash Command 或 Agent 扩展机制接入，不能直接用文本模型的 Base URL 调用。
- **Harness 权益**：个人版 Standard / Pro 附赠的 AgentStudio 工具额度，独立计量，**不占用 Credits**。

## 关键参数

### API Key 与 Base URL

三套计费体系的凭证互相隔离，必须配套使用：

| 体系 | API Key 前缀 | Base URL |
| --- | --- | --- |
| Token Plan | `sk-sp-` | Token Plan 专属 Base URL |
| Coding Plan | Coding Plan Key | `https://coding.dashscope.aliyuncs.com/v1` |
| 按量付费 / Harness | `sk-` | `https://dashscope.aliyuncs.com/compatible-mode/v1` |

> **注意**：`sk-` 开头的百炼通用 Key **仅用于抵扣个人版附赠的 Harness 权益额度，不能抵扣模型调用额度**。误用通用 Key 或通用地址 `dashscope.aliyuncs.com` 会产生独立的按量费用，且无法事后用 Credits 抵扣或退款。

### 思考模式参数

是否可调取决于具体模型与客户端，Token Plan 本身不提供统一的"推理等级"开关：

- `enable_thinking`：开启/关闭思考。
- `reasoning_effort`：调整推理力度（如 qwen4-max：`minimal`/`low`→`low`，`medium`/`high`→`high`，`xhigh`/`max`→`xhigh`，`none` 关闭）。
- `thinking_budget`：限制思考长度，范围 1–262144。

约束：qwen4-max 不能同时设置 `reasoning_effort` 与 `thinking_budget`；`auto` 模型不支持 `thinking_budget`（OpenAI 兼容）和 `thinking.budget_tokens`（Anthropic 兼容），需先固定到具体推理模型。

## 使用方式

### 快速接入

参考 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)，购买套餐并获取 API Key 后，用百炼 CLI 一键完成接入（以 Claude Code 为例，其他工具替换 `--agent` 值即可）：

```bash
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent claude-code --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

`--agent` 可选值：`claude-code`、`codex`、`qwen-code`、`openclaw`、`hermes`。

### Credits 计费与抵扣顺序

Credits 不等于 Token，单次消耗由输入 Token、缓存 Token、输出 Token 共同决定，不同模型单价不同。据 [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)，抵扣顺序为：

1. 当前订阅月的套餐额度（团队版为当前坐席月度额度）；
2. 用尽后抵扣用量包（团队版从共享用量包抵扣，优先扣最近到期的包）；
3. 全部用尽后调用被阻断，**不会自动转为按量计费**。

额度按订阅月自动重置（重置时间取决于订阅日期，非每月 1 日），未用完不结转。升级不重置周期、已用 Credits 不清零，新增额度按剩余秒数 ÷ 2,592,000 秒（固定 30 天）折算并向上取整。

降低消耗的常见手段：压缩上下文/新开对话、简单任务关闭思考、改用轻量模型（如 `qwen3.8-flash` 替代 `qwen3.8-max`）、减少不必要的工具与多 Agent 并行、利用缓存命中。每晚 22:00–次日 08:00 部分模型有 Credits 折扣。

### 权限授权

RAM 子账号使用前需主账号授予三类权限：Token Plan 权限（`AliyunTokenPlanReadOnlyAccess` / `AliyunTokenPlanFullAccess`）、费用中心权限（`AliyunBSSReadOnlyAccess` / `AliyunBSSFullAccess`）、百炼控制台账号管理权限。缺少费用中心权限时"我的订阅"页面可能显示为空。

> **注意**：[权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) 将费用中心只读/管理策略描述为按操作粒度选择，而 FAQ 中则表述为"个人版用 `AliyunBSSReadOnlyAccess`、团队版用 `AliyunBSSFullAccess`"。两处口径存在差异，实际授权请以控制台提示为准。

## 限制与注意事项

- **仅限交互式使用**：只能在编程/智能体工具中交互式调用，**禁止用于自动化脚本、应用后端、批量或定时任务等非交互场景**。违规可能导致订阅暂停或 API Key 封禁。
- **不可共享**：API Key 仅限订阅人本人使用，可配置到本人多台设备，但不得共享或公开泄露；多人协作请使用团队版。
- **并发建议**（个人版）：Lite 1–2、Essential 2–3、Standard 3–4、Pro 6–8 个 Agent。限流阈值随负载动态调整，不支持提升。
- **数据政策**：个人版使用期间输入与生成内容会用于服务改进与模型优化；团队版不使用对话数据训练模型。
- **退订**：个人版暂不支持退订（到期不续费即可）；团队版可按坐席退订，已有用量消耗的坐席不可退订。个人版与团队版不支持相互升级/更换。

### 常见报错速查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| `429 insufficient_quota` | 额度用尽 | 等待重置、升级或购买用量包 |
| `429 Requests rate limit exceeded` | 请求过密/并发超限 | 约 1 分钟后重试，降频减并发 |
| `401 InvalidApiKey` | Key 缺失/误用/过期/不完整 | 确认使用完整 `sk-sp-` Key |
| `401 Incorrect API key provided` | 误用通用 Base URL | 改用 Token Plan Base URL |
| `403 AccessDenied.Unpurchased` | 模型仅团队版支持 | 换个人版支持的模型或用团队版 |
| `404 model_not_found` | 模型名拼写错误或不在支持列表 | 核对大小写与模型 ID |
| `400 Range of input length` | 超出上下文长度 | 新建会话或压缩上下文 |

排查顺序：先确认 Key 前缀与 Base URL 配套 → 核对模型 ID 属于当前版本 → 在控制台确认额度是否用尽 → 区分是额度、限流还是鉴权错误。第三方工具（如 Claude Code）显示的 Token 用量常低于控制台，因系统提示词、工具 Schema、多轮历史、推理内容等隐藏消耗均计入 Credits 但不在工具中显示。

## 来源文档

- [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-guide)
- [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-overview)
- [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-usage-quota)
- [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-permissions-and-usage)
- [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-faq)



