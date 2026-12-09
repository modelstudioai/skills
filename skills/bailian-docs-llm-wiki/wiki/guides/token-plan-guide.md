# token plan guide

Token Plan 是阿里云百炼的 AI 模型订阅服务，以 Credits 作为统一计量单位，支持在 Claude Code、Codex、Qwen Code 等兼容工具中交互式调用模型。本文汇总接入方式、支持的模型与功能、Credits 计费与额度规则，以及使用限制和常见报错排查，帮助开发者快速完成配置并正确使用套餐额度。

## 版本与凭证边界

Token Plan 分为个人版（按套餐档位订阅）和团队版（按坐席订阅，提供坐席管理、成员用量分析和 SSO）。两者可同时购买，各自独立计费，额度不共享，API Key 不可混用，也不支持个人版直接升级为团队版坐席。详见 [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md)。

三套计费体系的凭证必须严格区分：

| 凭证 | 前缀 | 用途 |
| --- | --- | --- |
| Token Plan 专属 API Key | `sk-sp-` | 抵扣套餐额度和用量包，配合 Token Plan Base URL 使用 |
| 百炼通用 API Key | `sk-` | 仅用于抵扣个人版附赠的 Harness 权益额度，**不能抵扣模型调用额度** |
| Coding Plan API Key | — | 配合 `https://coding.dashscope.aliyuncs.com/v1` 使用 |

免费额度、资源包、节省计划和账户余额属于按量计费体系，与 Token Plan 额度相互独立。误用通用 Base URL（`dashscope.aliyuncs.com`）或其他计费模式的 Key 会产生按量费用，且无法事后用 Credits 抵扣或退款。

> **注意**：Harness 权益中的 MCP 工具（图像生成、视频生成等）使用 `sk-` Key 走 `dashscope.aliyuncs.com` 域名，这与"Token Plan 调用不得使用通用地址"的规则并不矛盾——前者计入 Harness 权益，后者指消耗 Credits 的模型调用。配置时务必按调用类型选择对应的 Key 和地址。

## 支持的模型与功能

- **个人版模型系列**：千问、万相、DeepSeek、智谱 AI、HappyHorse 等。
- **团队版模型系列**：千问、万相、DeepSeek、月之暗面、智谱 AI、MiniMax、HappyHorse 等。调用仅团队版支持的模型时，个人版会返回 `403 AccessDenied.Unpurchased`。
- **协议兼容**：兼容 OpenAI 和 Anthropic 协议，任何支持自定义 Base URL 和 API Key 的工具均可接入。
- **模型内置工具**：联网搜索、文搜图、图搜图、网页抓取、代码解释器，通过 Responses API 自动触发，按 Credits 抵扣。
- **多模态扩展**：图像生成、视频生成、语音合成/识别、实时语音对话需通过工具的 Skill、Slash Command 或 Agent 扩展机制接入，不能直接用文本模型的 Base URL 调用。
- **Harness 权益**：个人版 Standard 与 Pro 套餐附赠 AgentStudio 工具额度，独立计量，不占用 Credits。

### 思考模式参数

混合思考模型（如 qwen4-max、qwen3.8-max、qwen3.8-flash、qwen3.7-max、qwen3.7-plus）支持以下 API 参数：

| 参数 | 说明 |
| --- | --- |
| `enable_thinking` | 开启或关闭思考 |
| `reasoning_effort` | 调整推理力度；qwen4-max 上 `minimal`/`low` → `low`，`medium`/`high` → `high`，`xhigh`/`max` → `xhigh`，`none` 关闭思考 |
| `thinking_budget` | 限制思考长度，范围 1–262144 |

约束：qwen4-max 不能同时设置 `reasoning_effort` 和 `thinking_budget`；`auto` 模型不支持 `thinking_budget`（OpenAI 兼容）和 `thinking.budget_tokens`（Anthropic 兼容），需固定到具体模型后再设置。工具是否暴露思考等级设置由工具本身决定。

## 快速接入

安装百炼 CLI 后一条命令完成配置（以 Claude Code 为例，其他工具替换 `--agent` 参数即可）：

```bash
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent claude-code --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

支持的 `--agent` 值包括 `claude-code`、`codex`、`qwen-code`、`openclaw`、`hermes`。Qoder、Trae、WorkBuddy 等工具及通用接入方法见 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)。

## Credits 计费与额度规则

Credits 不等于 Token，单次请求消耗由输入 Token、缓存 Token 和输出 Token 按模型单价共同决定。以团队版 `qwen3.6-plus` 为例：输入 8,349 Token 消耗 1.67 Credits，缓存 40,794 Token 消耗 0.82 Credits，输出 573 Token 消耗 0.69 Credits，合计约 3.18 Credits。完整计费规则见 [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)。

### 抵扣顺序

1. 优先抵扣当前订阅月的套餐额度（团队版为当前坐席的月度额度）。
2. 套餐额度用尽后抵扣用量包；团队版从共享用量包抵扣，多个包时优先抵扣最近到期的。
3. 全部用尽后调用被阻断（`429 insufficient_quota`），**不会自动转为按量计费**。可等待重置、升级套餐/坐席或购买用量包。

### 重置与升级

- 额度按订阅月自动重置（以订阅日期为准，不是每月 1 日），未用完的额度不结转。
- 升级不重置周期、已用 Credits 不清零。新增额度按剩余时间折算：

```text
新增额度 = 剩余秒数 ÷ 2,592,000 × (新档月额度 − 旧档月额度)，向上取整
升级后当期总额度 = 升级前实际有效额度 + 新增额度
```

- 剩余秒数从**订单创建时间**起算，与支付时间无关；延迟支付不减少额度，但缩短高额度可用时间。
- 折算分母固定为 30 天，31 天周期升级时比例可能超过 100%，28 天则略低，属正常规则而非误差。
- 多次升级逐次叠加；包季/包年只对当前周期补差，未来周期按新档位满额发放。
- 续费仅延长有效期，不增加当期额度；不支持降配。

### 降低消耗的建议

- 压缩历史消息或新开对话；简单任务关闭思考模式。
- 非复杂任务改用轻量模型（如 `qwen3.8-flash` 替代 `qwen3.8-max`）。
- 减少不必要的工具调用、MCP 调用和多 Agent 并行；利用缓存命中降低输入单价。
- 视频等多模态任务消耗高且异步完成后统一结算，首次使用建议短时长、低分辨率试跑。
- 每晚 22:00–次日 08:00 部分模型有 Credits 折扣，具体以控制台为准。

> **注意**：第三方工具（如 Claude Code）显示的 Token 用量通常低于百炼控制台。系统提示词、工具 Schema、多轮历史、工具调用参数与返回、模型推理内容等均计入 Credits 但不在工具中显示，实际消耗以控制台**用量分析**为准。

## 权限与账号

RAM 子账号需主账号完成三项授权后才能购买和使用，详见 [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md)：

1. Token Plan 权限：`AliyunTokenPlanReadOnlyAccess` 或 `AliyunTokenPlanFullAccess`。
2. 费用中心权限：个人版 `AliyunBSSReadOnlyAccess`，团队版 `AliyunBSSFullAccess`。缺少此权限时"我的订阅"页面可能显示为空。
3. 百炼控制台的账号管理权限（管理员或订阅套餐权限）。

RAM 授权决定谁可以管理订阅，坐席分配决定谁可以使用模型，两者独立；团队版成员需分配坐席后才能获得 API Key。同一实名认证主体限购一份个人版和一份团队版，团队版最多 1,000 个坐席。

## 使用限制与注意事项

- **仅限交互式使用**：只能在编程工具和智能体工具中交互调用，禁止自动化脚本、应用后端或非交互式批量调用。违规可能导致订阅暂停或 API Key 封禁。
- **单人使用**：个人版 API Key 可配置到本人多台设备，但不可共享给他人；多人协作请使用团队版。Key 仅在生成时完整显示一次，重置后旧 Key 立即失效。
- **并发建议**（个人版）：Lite 1–2 个 Agent，Essential 2–3 个，Standard 3–4 个，Pro 6–8 个。限流阈值随负载动态调整，不支持提升；团队版同样存在动态并发限制，但不排队。
- **数据政策**：个人版使用期间模型输入与生成内容会用于服务改进与模型优化；团队版不使用对话数据训练模型。对数据敏感的场景应选择团队版。
- **退订**：个人版暂不支持退订，到期后不续费即可；团队版可按坐席退订，已有用量消耗的坐席不可退订。

## 常见报错排查

排查顺序：确认 Key 以 `sk-sp-` 开头且 Base URL 配套 → 确认模型 ID 在当前版本支持列表中（区分大小写）→ 在控制台确认额度 → 根据报错码定位。

| 报错 | 原因 | 处理 |
| --- | --- | --- |
| `429 insufficient_quota` | 套餐和用量包额度用尽 | 等待重置、升级或购买用量包 |
| `429 Requests rate limit exceeded` | 请求过密或触发并发上限 | 稍后重试，降低频率和并发 |
| `401 InvalidApiKey` | Key 缺失、误用其他计费模式 Key、订阅过期或复制不完整 | 检查 Key 前缀与完整性 |
| `401 Incorrect API key provided` | 误用百炼通用 Base URL | 改用 Token Plan Base URL |
| `404 model_not_found` | 模型名拼写错误或不在支持列表 | 核对模型 ID |
| `403 AccessDenied.Unpurchased` | 模型仅团队版支持 | 换用个人版支持的模型或订阅团队版 |
| `400 Range of input length...` | 超出模型上下文长度 | 新建会话或压缩上下文 |
| `502 Bad Gateway` | 服务端偶发异常 | 稍后重试 |

若发现产生了按量扣费，通常是开通前的调用或 Key/Base URL 配置错误所致，已产生费用无法用 Credits 抵扣，请立即修正配置。

## 来源文档

- [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-usage-quota)
- [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-overview)
- [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-guide)
- [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-faq)
- [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-permissions-and-usage)


