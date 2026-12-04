# token plan guide

Token Plan 是阿里云百炼的 AI 模型订阅服务，以 Credits 作为统一计量单位，通过专属 API Key（`sk-sp-` 前缀）在兼容的编程工具和智能体工具中交互式调用模型。本文汇总接入方式、关键参数、额度与计费规则、使用限制及常见报错排查，供开发者快速上手和日常运维参考。完整目录见 [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md)。

## 版本与支持的模型

| 维度 | 个人版 | 团队版 |
| --- | --- | --- |
| 订阅方式 | 按套餐档位（Lite / Essential / Standard / Pro） | 按坐席，最多 1,000 个坐席 |
| 额度归属 | 本人独立额度 + 用量包 | 坐席月度额度 + 共享用量包 |
| 高峰期 | 可能排队等待 | 多租户隔离，不排队 |
| 数据政策 | 输入与生成内容用于服务改进与模型优化 | 不使用对话数据训练模型 |

- 同一实名主体限购一份个人版和一份团队版，可同时持有，**额度不共享、API Key 不可混用**，也不支持个人版升级为团队版坐席。
- 支持千问、万相、DeepSeek、月之暗面、智谱 AI、MiniMax、HappyHorse、决策模型等，两个版本的模型范围不同；调用不在当前版本列表中的模型会返回 `403 AccessDenied.Unpurchased`。
- 协议层兼容 OpenAI 与 Anthropic，任何支持自定义 Base URL + API Key 的工具均可接入。官方已提供配置指南的工具包括 Qoder、Claude Code、Codex、Qwen Code、OpenClaw、Hermes Agent、Trae、DeepSeek Harness、WorkBuddy。
- 图像、视频、语音等多模态能力无法走文本协议，需通过工具的 Skill / Slash Command / Agent 扩展机制接入。
- 个人版 Standard 与 Pro 附赠 Harness 权益（AgentStudio 工具），使用百炼通用 API Key（`sk-`）调用，独立计量，不占用 Credits。

模型清单与工具接入细节见 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)。

## 接入方式

### 一键接入（推荐）

```bash
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent claude-code --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

`--agent` 可替换为 `codex`、`qwen-code`、`openclaw`、`hermes` 等；`--model auto` 由平台自动选择模型。

### 手动配置要点

- API Key 必须以 `sk-sp-` 开头，且只在生成时完整显示一次，请妥善保存。
- Base URL 必须使用 Token Plan 专用地址，**不要使用百炼通用地址 `dashscope.aliyuncs.com` 或 Coding Plan 的 `coding.dashscope.aliyuncs.com`**，否则会走按量计费或鉴权失败。
- 模型 ID 区分大小写，需与当前版本支持列表一致。
- 同一个 API Key 可配置到本人多台设备；重置后旧 Key 立即失效，需在所有设备更新。

## 关键参数

### 思考与推理控制

| 参数 | 说明 |
| --- | --- |
| `enable_thinking` | 开启/关闭思考模式（混合思考模型，如 qwen4-max、qwen3.8-max、qwen3.8-flash、qwen3.7-max、qwen3.7-plus） |
| `reasoning_effort` | 推理力度。qwen4-max：`minimal`/`low` → low，`medium`/`high` → high，`xhigh`/`max` → xhigh，`none` 关闭思考 |
| `thinking_budget` | 思考长度上限，取值 1–262144 |

约束：

- qwen4-max **不能同时设置** `reasoning_effort` 和 `thinking_budget`。
- `auto` 模型不支持 `thinking_budget`（OpenAI 兼容）和 `thinking.budget_tokens`（Anthropic 兼容），需先固定到具体模型。
- 客户端是否暴露"思考等级"选项由工具决定，Token Plan 侧无法额外开启。

### 并发建议（个人版）

| 档位 | 建议并发 |
| --- | --- |
| Lite | 1–2 个 Agent |
| Essential | 2–3 个 Agent |
| Standard | 3–4 个 Agent |
| Pro | 6–8 个 Agent |

TPM/RPM 阈值随整体负载动态调整，**不支持提升**；团队版同样存在动态并发上限。

## 额度与 Credits 计费

Credits 不等于 Token，单次请求消耗由输入 Token、缓存 Token、输出 Token 与模型单价共同决定。示例（团队版 `qwen3.6-plus`）：输入 8,349 Token → 1.67 Credits，缓存 40,794 Token → 0.82 Credits，输出 573 Token → 0.69 Credits，合计约 3.18 Credits。

**抵扣顺序**：

1. 当前订阅月的套餐额度（团队版为当前坐席月度额度）；
2. 用量包额度（团队版从共享用量包抵扣，多个包时优先扣最近到期的）；
3. 全部用尽后调用被阻断，**不会自动转按量计费**。

**额度规则**：

- 按订阅月重置，重置日取决于订阅日期而非每月 1 日；未用完额度不结转。
- 续费只延长有效期，不增加当期额度；加购坐席按剩余时长折算并统一到期。
- 升级不重置周期、已用 Credits 不清零：

```text
升级后当期总额度 = 升级前实际有效额度 + 新增额度
新增额度 = 剩余秒数 ÷ 2,592,000 × (新档月额度 − 旧档月额度)   # 向上取整
补差金额 = (新档价格 − 旧档价格) × 剩余秒数 ÷ 2,592,000
```

- 剩余秒数从**订单创建时间**起算（非支付时间）；分母固定 30 天，31 天周期折算可能略超 100%，28 天略低，属正常规则。
- 多次升级以上次升级后的实际有效额度为基数逐次叠加；包季/包年只对当前周期补差，未来周期按新档满额发放。
- 不支持降配；个人版暂不支持退订，团队版可按坐席退订（已有消耗的坐席不可退）。

**降低消耗**：压缩历史或新开对话、简单任务关闭思考、非复杂任务改用轻量模型（如 `qwen3.8-flash` 替代 `qwen3.8-max`）、减少不必要的工具/MCP/多 Agent 并行、利用缓存命中。部分模型在每晚 22:00–次日 08:00 有 Credits 折扣。视频等异步多模态任务在完成后统一结算，集中提交容易快速触顶，建议先用短时长、低分辨率试跑。

公式推导、示例与控制台查看方式见 [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)。

## 权限与账号

RAM 子账号需主账号完成三项授权后才能购买、管理或调用：

1. Token Plan 权限：`AliyunTokenPlanReadOnlyAccess`（只读）或 `AliyunTokenPlanFullAccess`（管理）；
2. 费用中心权限：`AliyunBSSReadOnlyAccess` 或 `AliyunBSSFullAccess`；
3. 百炼控制台账号管理中分配管理员或订阅套餐权限。

> **注意**：关于费用中心策略，[权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) 给出的是"只读或管理二选一"，而 [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) 进一步区分个人版用 `AliyunBSSReadOnlyAccess`、团队版用 `AliyunBSSFullAccess`。团队版场景建议直接授予 `AliyunBSSFullAccess`，以较严格的口径为准。

其他要点：

- RAM 子账号无需单独实名认证；缺少费用中心权限时"我的订阅"页面会显示为空。
- RAM 授权（谁能管理订阅）与坐席分配（谁能使用模型）是两个独立概念，团队版成员仍需分配坐席才能获得 API Key。
- 团队成员无法查看团队订阅、坐席额度和共享用量包余量，需由所有者或管理员查看。

## 使用限制

- **仅限交互式使用**：只能在编程工具和智能体工具（Claude Code、Grok Build、Qwen Code、Qoder、OpenClaw 等）中交互式调用，**禁止用于自动化脚本、应用后端、批量任务、定时任务等非交互场景**。违规可能导致订阅暂停或 API Key 封禁。
- **禁止共享**：个人版限订阅人本人使用，不可多人共用账号或 API Key；多人协作请使用团队版。
- Token Plan 不提供试用额度或赠送 Token；百炼平台的模型免费额度属于按量计费体系，与 Token Plan 额度相互独立。
- 学生代金券不可用于购买 Token Plan；新用户限时价按"同一用户"（关联账号）判定，仅可享受一次。
- 已产生的按量费用无法用 Credits 事后抵扣或退款。

## 报错排查

先区分四类现象：

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| `429 insufficient_quota` | 套餐与用量包额度用尽 | 等待重置、升级套餐/坐席、购买用量包 |
| `429 Requests rate limit exceeded` | 请求过密或并发超限 | 等约 1 分钟重试，降频率/减并发 |
| 并发限制 | Agent 数超过档位建议值 | 减少并行 Agent 或升档 |
| `401` / `403` / `404` | Key、Base URL 或模型配置错误 | 检查 Key 前缀、Base URL、模型 ID |

高频错误对照：

- `401 InvalidApiKey: Invalid API-key provided.`：误用按量计费 Key 或 Coding Plan Key、订阅过期、Key 复制不完整。
- `401 Incorrect API key provided` / `invalid access token or token expired`：Base URL 用错（通用地址或 Coding Plan 地址）。
- `404 model_not_found`：模型名拼写错误或不在支持列表。
- `403 AccessDenied.Unpurchased`：该模型仅团队版支持。
- `400 Range of input length should be [1, xxx]`：超出上下文长度，新建会话或压缩上下文。
- `400 invalid_parameter_error: Unexpected item type in content.`：向纯文本模型传了图像等内容。
- 图像/视频生成模型报 `400`：这类模型使用独立接口，需通过工具扩展机制接入。

排查顺序：确认 `sk-sp-` Key 与配套 Base URL → 确认模型 ID 属于当前版本 → 在控制台"我的订阅/用量分析"确认额度 → 再看具体错误码。完整错误表见 [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md)。

> **注意**：第三方工具（如 Claude Code）显示的 Token 数通常低于控制台 Credits 明细，原因是系统提示词、工具 Schema、多轮历史、工具返回结果、推理内容等均计入 Credits 但不在工具中展示；若"用量为 0 却仍在调用"，多半是误用了 `sk-` 通用 Key 走了按量计费，请立即检查 Key 与 Base URL。

## 来源文档

- [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-guide)
- [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-usage-quota)
- [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-permissions-and-usage)
- [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-overview)
- [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-faq)



