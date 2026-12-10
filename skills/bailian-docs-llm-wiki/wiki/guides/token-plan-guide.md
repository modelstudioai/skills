# token plan guide

Token Plan 是阿里云百炼的 AI 模型订阅服务，以 Credits 作为统一计量单位，供开发者在兼容 OpenAI / Anthropic 协议的编程工具与智能体工具中交互式调用模型。本文汇总接入方式、支持的模型与功能、Credits 计费与额度规则、使用限制及常见报错排查，便于快速完成配置并控制消耗。完整目录见 [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md)。

## 版本与凭证边界

| 维度 | 个人版 | 团队版 |
| --- | --- | --- |
| 订阅方式 | 按套餐档位（Lite / Essential / Standard / Pro） | 按坐席，最多 1,000 个坐席 |
| 额度归属 | 账号独享 | 每坐席独立月度额度 + 共享用量包 |
| 高峰期 | 可能排队等待 | 多租户隔离，不排队 |
| 数据政策 | 输入与生成内容用于服务改进与模型优化 | 不使用对话数据训练模型 |

同一实名主体限购一份个人版和一份团队版，可同时持有、独立计费，额度不共享；个人版不支持升级或更换为团队版坐席，两版 API Key 不可混用。

**三类凭证必须严格区分：**

- `sk-sp-` 开头的 Token Plan 专属 API Key：抵扣套餐额度与用量包，必须配套 Token Plan Base URL。
- `sk-` 开头的百炼通用 API Key：仅用于抵扣个人版附赠的 Harness 权益额度，**不能抵扣模型调用额度**。
- Coding Plan Key + `https://coding.dashscope.aliyuncs.com/v1`：独立体系。

免费额度、资源包、节省计划与账户余额属于按量计费体系，与 Token Plan 额度相互独立。详见 [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)。

> **注意**：误用百炼通用地址 `dashscope.aliyuncs.com` 或 Coding Plan 的 Key 会产生按量扣费，已产生的费用无法用 Credits 事后抵扣或退款。开通 Token Plan 之前的调用同样不被套餐覆盖。

## 支持的模型与功能

- **个人版模型系列**：千问、万相、DeepSeek、智谱 AI、HappyHorse 等。
- **团队版模型系列**：千问、万相、DeepSeek、月之暗面、智谱 AI、MiniMax、HappyHorse 等。
- **协议兼容**：OpenAI 与 Anthropic 协议，任何支持自定义 Base URL + API Key 的工具均可接入（Claude Code、Codex、Qwen Code、Qoder、OpenClaw、Hermes Agent、Trae、Cline、Grok Build 等）。
- **模型内置工具**：联网搜索、文搜图、图搜图、网页抓取、代码解释器，通过 Responses API 自动触发，按 Credits 抵扣。
- **Harness 权益**：个人版 Standard / Pro 附赠 AgentStudio 工具额度与折扣，使用 `sk-` Key 调用，独立计量，不占用 Credits。
- **多模态扩展**：图像生成、视频生成、语音合成/识别、实时语音对话需通过工具的 Skill、Slash Command 或 Agent 扩展机制接入，不能用文本模型的 Base URL 直接调用。

### 思考模式参数

| 参数 | 说明 |
| --- | --- |
| `enable_thinking` | 开启/关闭思考 |
| `reasoning_effort` | 推理力度；qwen4-max 下 `minimal`/`low`→`low`，`medium`/`high`→`high`，`xhigh`/`max`→`xhigh`，`none` 关闭 |
| `thinking_budget` | 思考长度上限，范围 1–262144 |

约束：qwen4-max 不能同时设置 `reasoning_effort` 与 `thinking_budget`；`auto` 不支持 `thinking_budget`（OpenAI 兼容）和 `thinking.budget_tokens`（Anthropic 兼容），需先固定到具体模型。工具是否暴露该设置由客户端决定。

> **注意**：[Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) 中的示例模型 ID（如 `qwen3.6-plus`、`qwen3.8-flash`、`qwen4-max`）仅为文档举例，实际可用模型 ID 随版本更新，请以控制台「个人版/团队版支持的模型」列表为准，拼写需区分大小写。

## 快速接入

购买套餐并在控制台获取 `sk-sp-` API Key 后，用百炼 CLI 一键配置（以 Claude Code 为例，其他 Agent 替换 `--agent` 值即可）：

```bash
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent claude-code --region cn-beijing \
  --api-key $TOKEN_PLAN_API_KEY --model auto
```

`--agent` 可选 `claude-code`、`codex`、`qwen-code`、`openclaw`、`hermes`。API Key 仅在生成时完整显示一次，请妥善保存。各工具的详细配置步骤见 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)。

## Credits 计费与额度规则

### 消耗构成

Credits ≠ Token。单次请求消耗由输入 Token、缓存 Token、输出 Token 分别按模型单价折算后累加。示例（团队版某 plus 模型）：

| Token 类型 | 数量 | Credits |
| --- | --- | --- |
| 输入 | 8,349 | 1.67 |
| 缓存 | 40,794 | 0.82 |
| 输出 | 573 | 0.69 |
| 合计 | — | ≈ 3.18 |

主要影响因素：模型单价、上下文长度、思考模式、工具/MCP/子任务调用次数、缓存命中率。视频等多模态任务随时长与分辨率上升，异步任务完成后统一结算，集中提交容易快速触顶。

### 抵扣顺序

1. 当前订阅月的套餐额度（团队版为当前坐席月度额度）。
2. 用尽后抵扣用量包；团队版走共享用量包，多个包时优先抵扣最近到期的。
3. 全部用尽后调用被阻断（`429 insufficient_quota`），**不会自动转按量计费**。

Harness 权益不参与该顺序。

### 重置、升级与续费

- 额度按**订阅月**重置（取决于订阅日期，非每月 1 日），未用完不结转。
- 升级不重置周期、已用 Credits 不清零：

```text
当前周期总额度 = 升级前实际有效额度 + 新增额度
新增额度 = 剩余秒数 ÷ 2,592,000 × (新档月额度 − 旧档月额度)，向上取整
补差金额 = (新档价格 − 旧档价格) × 剩余秒数 ÷ 2,592,000
```

- 剩余秒数从**订单创建时间**起算，与支付时间无关；延迟支付不减少额度，但高额度可用时间变短。
- 分母固定 30 天，31 天周期折算比例可能 >100%，28 天略低，属正常规则而非误差。
- 多次升级以上次升级后的实际有效额度为基数逐次叠加；包季/包年只补当前周期，未来周期按新档满额发放。
- 续费仅延长有效期，不增加当期额度；不支持降配；个人版暂不支持退订，团队版可按坐席退订（已有消耗的坐席不可退）。
- 续费或重新购买不会变更已分配坐席的 API Key。

### 降低消耗

压缩历史或新开对话；简单任务关闭思考；非复杂任务改用轻量模型；减少不必要的工具/MCP/多 Agent 并行；利用缓存。每晚 22:00–次日 08:00 部分模型有 Credits 折扣，具体模型与有效期以控制台公告为准。

### 用量查看

个人版在控制台「个人版用量详情」、团队管理员在「团队用量分析」按坐席查看总额度、已用 Credits 与百分比（团队版不跨坐席合并）。升级后总额度不是新档满额，已用百分比会因分母变大而下降。

## 权限与使用规范

RAM 子账号需主账号授予三类权限，详见 [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md)：

1. Token Plan：`AliyunTokenPlanReadOnlyAccess` / `AliyunTokenPlanFullAccess`
2. 费用中心：`AliyunBSSReadOnlyAccess`（个人版）/ `AliyunBSSFullAccess`（团队版）
3. 百炼控制台账号管理中的管理员或订阅套餐权限

缺少费用中心权限时「我的订阅」页面可能为空。RAM 授权决定谁能管理订阅，坐席分配决定谁能调用模型，两者独立；RAM 子账号无需单独实名认证。

**硬性限制：**

- 仅限编程工具与智能体工具中**交互式使用**，禁止自动化脚本、应用后端及任何非交互式批量调用；违规可能暂停订阅或封禁 Key。
- 个人版限单人使用，API Key 不可共享或公开；同一 Key 可配置到本人多台设备，重置后旧 Key 立即失效。
- 团队成员无法查看团队订阅、坐席额度与共享用量包余量。

**并发建议（个人版）**：Lite 1–2、Essential 2–3、Standard 3–4、Pro 6–8 个 Agent。TPM/RPM 阈值随负载动态调整且不支持提升；团队版同样存在动态并发上限。

## 报错排查

先确认 Key 前缀为 `sk-sp-` 且 Base URL 配套 → 模型 ID 在支持列表内 → 控制台确认额度 → 再看错误码。

| 报错 | 原因 | 处理 |
| --- | --- | --- |
| `429 insufficient_quota` | 套餐与用量包额度用尽 | 等待重置 / 升级 / 购买用量包 |
| `429 Requests rate limit exceeded` | 请求过密或并发超限 | 降频、减并发、稍后重试 |
| `401 InvalidApiKey` | 未带 Key、误用按量或 Coding Plan Key、Key 不完整、订阅过期 | 检查 Key 完整性与来源 |
| `401 Incorrect API key provided` | 误用 `dashscope.aliyuncs.com` | 换 Token Plan Base URL |
| `403 AccessDenied.Unpurchased` | 模型仅团队版支持 | 换模型或用团队版 |
| `404 model_not_found` | 模型名拼写错误或不在列表 | 核对大小写与模型 ID |
| `400 Range of input length...` | 超出上下文长度 | 新建会话或压缩上下文 |
| `400 Unexpected item type in content` | 向纯文本模型传入图像 | 换支持该模态的模型 |
| `502 Bad Gateway` | 服务端偶发异常 | 稍后重试 |

第三方工具（如 Claude Code）显示的 Token 数常低于控制台：系统提示词、工具 Schema、多轮历史、工具返回结果、推理内容等均计入 Credits 但不在工具中展示。若「用量为 0 但仍有调用」，多半是误用了 `sk-` 通用 Key 并产生按量计费。

## 来源文档

- [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-guide)
- [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-usage-quota)
- [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-overview)
- [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-faq)
- [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-permissions-and-usage)


