# token plan guide

Token Plan 是阿里云百炼的 AI 模型订阅服务，以 **Credits** 作为统一计量单位，通过专属 API Key（`sk-sp-` 开头）在兼容的编程工具与智能体工具中交互式调用模型。它与百炼按量计费体系（免费额度、资源包、节省计划、账户余额）完全独立，额度用尽后调用被阻断，不会自动转为按量计费。本文汇总模型与功能范围、关键参数、接入方式、额度规则与使用限制，入口索引见 [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md)。

## 支持的模型与功能

| 能力 | 个人版 | 团队版 |
| --- | --- | --- |
| 模型系列 | 千问、万相、DeepSeek、智谱 AI、HappyHorse 等 | 千问、万相、DeepSeek、月之暗面、智谱 AI、MiniMax、HappyHorse 等 |
| 模型内置工具（联网搜索、文搜图、图搜图、网页抓取、代码解释器） | 支持，通过 Responses API 自动触发，按 Credits 抵扣 | 同左 |
| Harness 权益（AgentStudio 工具） | Standard / Pro 套餐附赠，独立计量，不占 Credits | 不适用 |
| 协议兼容 | OpenAI / Anthropic | OpenAI / Anthropic |
| 坐席管理、成员用量分析、SSO | 无 | 有 |

- 图像、视频、语音等非文本能力无法通过文本协议直接调用，需借助工具的 Skill、Slash Command 或 Agent 扩展机制接入，参见 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md) 中的「接入其他模型」。
- 个人版与团队版可同时持有，各自独立计费、额度不共享，API Key 不可混用，也不支持个人版升级为团队版坐席。

> **注意**：各文档中出现的模型 ID 示例并不一致（[用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md) 以 `qwen3.6-plus`、`qwen3.8-flash`/`qwen3.8-max` 举例，[Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) 则列出 `qwen4-max`、`qwen3.7-max` 等）。模型 ID 区分大小写且分版本支持，实际可用清单以控制台「个人版/团队版支持的模型」页面为准。

## 关键参数

### 接入参数

| 参数 | 说明 |
| --- | --- |
| API Key | 必须以 `sk-sp-` 开头，仅在生成时完整显示一次；与 Token Plan Base URL 配套使用 |
| Base URL | Token Plan 专用地址，**不是** `dashscope.aliyuncs.com`，也不是 Coding Plan 的 `https://coding.dashscope.aliyuncs.com/v1` |
| `--region` | 示例为 `cn-beijing` |
| `--agent` | `claude-code` / `codex` / `qwen-code` / `openclaw` / `hermes` 等 |
| `--model` | `auto` 或具体模型 ID |

### 思考 / 推理控制

Token Plan 本身不提供统一的「推理等级」开关，是否可设置取决于模型与客户端：

- `enable_thinking`：开启或关闭思考（混合思考模型，如 qwen4-max、qwen3.8-max、qwen3.8-flash、qwen3.7-max/plus）。
- `reasoning_effort`：推理力度。以 qwen4-max 为例，`minimal`/`low` → `low`，`medium`/`high` → `high`，`xhigh`/`max` → `xhigh`，`none` 关闭思考。
- `thinking_budget`：思考长度上限，取值 1–262144。
- qwen4-max **不能同时**设置 `reasoning_effort` 和 `thinking_budget`。
- `auto` 模型不支持 `thinking_budget`（OpenAI 兼容）与 `thinking.budget_tokens`（Anthropic 兼容），需先固定到具体推理模型。
- 客户端未暴露该选项时，无法从 Token Plan 侧额外开启。

## 使用方式

### 1. 购买并获取 API Key

在百炼控制台购买套餐后获取 Token Plan 专属 API Key。RAM 子账号需主账号授予 `AliyunTokenPlanReadOnlyAccess`/`AliyunTokenPlanFullAccess`、费用中心 `AliyunBSSReadOnlyAccess`（个人版）或 `AliyunBSSFullAccess`（团队版），并在账号管理中分配权限；缺少费用中心权限时「我的订阅」页面会显示为空。详见 [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md)。

### 2. 一键接入 AI 工具

```bash
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent claude-code --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

将 `--agent` 替换为 `codex`、`qwen-code`、`openclaw`、`hermes` 即可接入对应工具。Qoder、Trae、DeepSeek Harness、WorkBuddy 等按各自接入指南配置；任何支持自定义 Base URL + API Key 的工具可通过通用接入指南配置。

### 3. Harness 权益配置（个人版 Standard / Pro）

```bash
bl auth login --console
bl config show   # 读取 config_file 中的 api_key
```

- 自研工具走 MCP（HTTP Streamable），请求头 `Authorization: Bearer ${DASHSCOPE_API_KEY}`，地址形如 `https://dashscope.aliyuncs.com/api/v1/mcps/<Service>/mcp`（TextGenerateImage、VideoGenerate、CodeInterpreter、EnhancedSearch、WebFetch、VerticalSearch、TextGenerateSpeech、SpeechGenerateText）。
- 基础设施服务（RAG 知识库、Memory 记忆库、Managed Agent）通过 `bl knowledge` / `bl memory` / `bl managed-agent` 命令体验，或用 `api_key` 写代码接入。

> **注意**：Harness 使用百炼通用 API Key（`sk-`）与 `dashscope.aliyuncs.com` 地址，**只能抵扣 Harness 权益额度，不能抵扣模型调用额度**；模型调用必须使用 `sk-sp-` Key + Token Plan Base URL。两套凭证与地址不可互换，误用会产生按量计费或 401 报错。

## 额度与计费

### 抵扣顺序

1. 当前订阅月的套餐额度（团队版为当前坐席月度额度）。
2. 用尽后抵扣用量包；团队版从共享用量包抵扣，多包时优先扣最近到期的。
3. 全部用尽 → 消耗 Credits 的调用被阻断（`429 insufficient_quota`），不转按量计费。

Harness 权益不参与上述顺序。

### 重置与升级

- 按**订阅月**重置（取决于订阅日期，非每月 1 日），未用完额度不结转。
- 续费只延长有效期，不增加当期额度；不支持降配。
- 升级不重置周期、已用 Credits 不清零：

```text
升级后当期总额度 = 升级前实际有效额度 + 新增额度
新增额度 = 剩余秒数 ÷ 2,592,000 × (新档月额度 − 旧档月额度)   # 向上取整
补差金额 = (新档价格 − 旧档价格) × 剩余秒数 ÷ 2,592,000
```

剩余秒数从**订单创建时间**起算（与支付时间无关，但新额度支付后才生效）；分母固定 30 天，故 31 天周期折算可能 >100%、28 天略低，属正常规则。多次升级逐次叠加；包季/包年只对当前周期补差，未来周期按新档满额发放。

### Credits 消耗与优化

单次消耗由输入 Token、缓存 Token、输出 Token 与模型单价共同决定（示例：8,349 输入 + 40,794 缓存 + 573 输出 ≈ 3.18 Credits）。降低消耗的做法：

- 压缩历史消息或新开对话；简单任务关闭思考。
- 非复杂任务改用轻量模型；减少不必要的工具/MCP 调用与多 Agent 并行。
- 利用缓存命中（单价低于普通输入 Token）。
- 视频等多模态异步任务完成后统一结算，集中提交易触顶，先低时长/低分辨率试跑。
- 每晚 22:00–次日 08:00 部分模型有 Credits 折扣，具体模型与有效期见控制台。

第三方工具（如 Claude Code）显示的 Token 数通常低于控制台，因为系统提示词、工具 Schema、多轮历史、工具返回结果、推理内容等均计入 Credits 但不在工具中展示。

## 限制与注意事项

- **使用范围**：仅限编程工具与智能体工具中的**交互式**使用；禁止自动化脚本、自定义应用后端及任何非交互式批量调用。违规可能导致订阅暂停或 API Key 封禁。
- **单人使用**：个人版限订阅人本人，可配置到本人多台设备，但不可共享或公开泄露；多人协作请用团队版（同一实名主体限购一份个人版 + 一份团队版，团队版最多 1,000 坐席）。
- **并发建议（个人版）**：Lite 1–2、Essential 2–3、Standard 3–4、Pro 6–8 个 Agent。
- **限流**：TPM/RPM 阈值随负载动态调整，不支持提升；触发后稍后重试并精简上下文。
- **数据政策**：个人版使用期间输入与生成内容用于服务改进与模型优化；团队版不使用对话数据训练模型。
- **退订**：个人版暂不支持退订，到期不续费即可；团队版可按坐席退订，已产生消耗的坐席不可退，退款 1–3 个工作日原路退回。
- **无试用额度**：套餐本身不含免费赠送 Token；平台侧的模型免费额度属独立体系。

> **注意**：FAQ 中「任何支持自定义 Base URL 和 API Key 的工具均可接入」描述的是**协议兼容性**，不等于放开调用场景；实际使用范围以 [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) 的交互式限制为准。

> **注意**：团队版「高峰期不排队」与「存在并发限制」并不冲突——前者指多租户隔离下的吞吐表现，后者是平台按负载动态调整的并发上限，触发后仍需重试。

## 常见报错速查

| 报错 | 原因 | 处理 |
| --- | --- | --- |
| `401 No API-key provided` | 未携带 Key | 生成并配置 Key |
| `401 Invalid API-key provided` | 误用按量/Coding Plan Key、订阅过期、Key 不完整 | 确认 `sk-sp-` Key 完整无空格 |
| `401 Incorrect API key provided` | 误用通用 Base URL `dashscope.aliyuncs.com` | 换 Token Plan Base URL |
| `401 invalid access token or token expired` | 误用 Coding Plan Base URL | 换 Token Plan Base URL |
| `403 AccessDenied.Unpurchased` | 该模型仅团队版支持 | 换模型或改用团队版 |
| `404 model_not_found` | 模型 ID 拼写/大小写错误或不在支持列表 | 核对模型 ID |
| `400 Range of input length should be [1, xxx]` | 超出上下文长度 | 新建会话或压缩上下文 |
| `400 Unexpected item type in content` | 向纯文本模型传入图像 | 换支持该模态的模型 |
| `429 insufficient_quota` | 额度用尽 | 等待重置 / 升级 / 购买用量包 |
| `429 Requests rate limit exceeded` | 请求过密或并发超限 | 降频、减并发后重试 |
| `502 Bad Gateway` | 服务端偶发异常 | 稍后重试 |

排查顺序：Key 前缀与 Base URL 是否配套 → 模型 ID 是否在当前版本支持列表 → 控制台额度是否用尽 → 区分额度、限流、并发与鉴权错误。更多细节见 [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md)。

## 来源文档

- [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-usage-quota)
- [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-overview)
- [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-guide)
- [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-faq)
- [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-permissions-and-usage)


