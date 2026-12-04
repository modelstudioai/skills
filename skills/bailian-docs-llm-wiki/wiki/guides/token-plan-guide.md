# token plan guide

Token Plan 是阿里云百炼的 AI 模型订阅服务，以 Credits 作为统一计量单位，通过专属 API Key（`sk-sp-` 前缀）在兼容的编程与智能体工具中交互式调用模型。本文汇总接入方式、关键参数、额度计费规则和使用限制，供开发者快速查阅；完整条款以 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md) 及各专项文档为准。

## 版本与支持范围

| 维度 | 个人版 | 团队版 |
| --- | --- | --- |
| 订阅方式 | 按套餐档位（Lite / Essential / Standard / Pro） | 按坐席，最多 1,000 个坐席 |
| 额度归属 | 账号独享 | 坐席独立月度额度 + 共享用量包 |
| 数据政策 | 输入与生成内容用于服务改进与模型优化 | 不使用对话数据训练模型 |
| 高峰期 | 可能排队 | 多租户隔离，不排队 |
| Harness 权益 | Standard / Pro 附赠 | 无 |

- 同一实名主体限购一份个人版和一份团队版，可同时持有，**额度不共享、API Key 不可混用**，不支持个人版转团队版。
- 支持千问、万相、DeepSeek、月之暗面、智谱 AI、MiniMax、HappyHorse、决策模型等，两个版本模型范围不同，以控制台支持列表为准。
- 协议兼容 OpenAI 与 Anthropic，任何支持自定义 Base URL + API Key 的工具均可接入：Claude Code、Codex、Qwen Code、Cursor、Cline、Qoder、OpenClaw、Hermes Agent、Trae、DeepSeek Harness、WorkBuddy 等。
- 图像、视频、语音等多模态能力无法走文本协议，需通过工具的 Skill / Slash Command / Agent 扩展机制接入。

## 接入方式

### 凭证边界

三套计费体系的 Key 与 Base URL **相互隔离，必须配套使用**：

| 体系 | API Key | Base URL |
| --- | --- | --- |
| Token Plan | `sk-sp-` | Token Plan 专属 Base URL |
| Coding Plan | Coding Plan Key | `https://coding.dashscope.aliyuncs.com/v1` |
| 按量付费 | `sk-` | `https://dashscope.aliyuncs.com/compatible-mode/v1` |

`sk-` 通用 Key 在 Token Plan 场景下**仅用于抵扣 Harness 权益额度，不能抵扣模型调用额度**。免费额度、资源包、节省计划、账户余额属于按量计费体系，与 Token Plan 额度互不相通。

### CLI 一键接入

```bash
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent claude-code --region cn-beijing \
  --api-key $TOKEN_PLAN_API_KEY --model auto
```

`--agent` 可替换为 `codex`、`qwen-code`、`openclaw`、`hermes`。其他工具按各自指南手动填写 Base URL 与 Key，详见 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)。

### RAM 子账号授权

主账号需完成三项授权后子账号才能购买或使用：

1. `AliyunTokenPlanReadOnlyAccess`（只读）或 `AliyunTokenPlanFullAccess`（管理）
2. `AliyunBSSReadOnlyAccess`（只读）或 `AliyunBSSFullAccess`（管理）
3. 百炼控制台账号管理中分配管理员或订阅套餐权限

RAM 授权决定管理权限，实际调用仍需对应的 Token Plan API Key；团队版成员还需被分配坐席。缺少费用中心权限时「我的订阅」页面会显示为空。

> **注意**：[权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) 中费用中心策略为「只读或管理二选一」，而 [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) 明确区分「个人版 `AliyunBSSReadOnlyAccess`、团队版 `AliyunBSSFullAccess`」。团队版建议直接授予 `AliyunBSSFullAccess`，避免退订、续费等操作受限。

## 关键参数

### 思考模式控制

Token Plan 本身不提供统一的「推理等级」开关，是否可调取决于模型与客户端：

| 参数 | 说明 |
| --- | --- |
| `enable_thinking` | 开启/关闭思考，适用于 qwen4-max、qwen3.8-max、qwen3.8-flash、qwen3.7-max、qwen3.7-plus 等混合思考模型 |
| `reasoning_effort` | 推理力度。qwen4-max 映射：`minimal`/`low` → `low`，`medium`/`high` → `high`，`xhigh`/`max` → `xhigh`，`none` 关闭思考 |
| `thinking_budget` | 思考长度上限，取值 1–262144 |

约束：

- qwen4-max **不能同时设置** `reasoning_effort` 和 `thinking_budget`。
- `auto` 模型不支持 `thinking_budget`（OpenAI 兼容）与 `thinking.budget_tokens`（Anthropic 兼容），需先固定到具体模型。
- 工具未暴露该选项时，无法从 Token Plan 侧额外开启。

### Credits 消耗

Credits ≠ Token。单次请求消耗由输入 Token、缓存 Token、输出 Token 分别按模型单价折算。以团队版 `qwen3.6-plus` 为例：

| Token 类型 | 数量 | 消耗 Credits |
| --- | --- | --- |
| 输入 | 8,349 | 1.67 |
| 缓存 | 40,794 | 0.82 |
| 输出 | 573 | 0.69 |
| 合计 | — | 约 3.18 |

主要影响因素：模型单价、上下文长度、思考模式、工具/MCP/子任务调用次数、缓存命中率。系统提示词、工具 Schema、多轮历史、工具返回结果、推理内容均计入 Credits，但第三方工具（如 Claude Code）通常不显示，因此其统计值会低于控制台。

降本手段：压缩历史或新开对话、简单任务关闭思考、非复杂任务改用轻量模型（如 `qwen3.8-flash` 替代 `qwen3.8-max`）、减少不必要的 MCP 与多 Agent 并行、利用缓存。每晚 22:00–次日 08:00 部分模型有 Credits 折扣。

## 额度与计费规则

### 抵扣顺序

1. 当前订阅月的套餐额度（团队版为当前坐席月度额度）
2. 用量包额度（团队版从共享用量包抵扣，多个包时优先扣最近到期的）
3. 全部用尽后调用被阻断，**不会自动转按量计费**

Harness 权益不参与上述顺序，独立计量。

### 重置与升级

- 额度按**订阅月**重置，重置日取决于订阅日期而非每月 1 日；未用完额度不结转。
- 续费只延长有效期，不增加当期额度；加购坐席按剩余时长折算并统一到期。
- 升级不重置周期、已用 Credits 不清零：

```text
升级后当期总额度 = 升级前实际有效额度 + 新增额度
新增额度 = 剩余秒数 ÷ 2,592,000 × (新档月额度 − 旧档月额度)，向上取整
补差金额 = (新档价格 − 旧档价格) × 剩余秒数 ÷ 2,592,000
```

要点：剩余秒数从**订单创建时间**起算（延迟支付不减少额度，但缩短高额度可用时间）；分母固定 30 天，31 天周期折算比例可能 >100%，28 天则略低，属正常规则；多次升级逐次叠加；包季/包年只对当前及未来周期生效。完整推导与示例见 [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)。

- 不支持降配；个人版暂不支持退订，团队版可按坐席退订（已有消耗的坐席不可退）。
- 续费、到期重购、退订重购均不变更已分配坐席的 API Key。

### 用量查看

个人版在控制台「个人版用量详情」、团队管理员在「团队用量分析」按坐席查看总额度、已用 Credits 与百分比。团队版不跨坐席合并，普通成员无权查看团队额度与共享包余量。

## 限制与注意事项

- **使用范围**：仅限编程工具与智能体工具中的**交互式**使用，禁止自动化脚本、应用后端、批量/定时任务等非交互场景。违规可能导致订阅暂停或 Key 封禁。
- **单人使用**：个人版 Key 可配置到本人多台设备，但不可共享或公开泄露；多人协作请用团队版。Key 仅在生成时完整显示一次，重置后旧 Key 立即失效。
- **并发建议**（个人版）：Lite 1–2、Essential 2–3、Standard 3–4、Pro 6–8 个 Agent。团队版同样存在动态并发上限。
- **限流**：TPM/RPM 阈值随负载动态调整，**不支持提升**；触发后等待约 1 分钟重试。
- **多模态结算**：视频等异步任务完成后统一结算，集中提交易快速触顶，建议先用短时长、低分辨率试跑。
- **按量扣费排查**：开通前的调用、误用 `sk-` Key 或 `dashscope.aliyuncs.com` 通用地址都会走按量计费，已产生费用无法用 Credits 事后抵扣或退款。

### 报错速查

| 报错 | 原因 | 处理 |
| --- | --- | --- |
| `429 insufficient_quota` | 套餐与用量包额度用尽 | 等待重置 / 升级 / 购买用量包 |
| `429 Requests rate limit exceeded` | 请求过密或并发超限 | 等约 1 分钟，降频率与并发 |
| `401 InvalidApiKey` | 未携带 Key、误用按量或 Coding Plan Key、订阅过期、Key 不完整 | 核对 `sk-sp-` 前缀与完整性 |
| `401 Incorrect API key provided` / `invalid access token` | Base URL 用错 | 改用 Token Plan Base URL |
| `404 model_not_found` | 模型 ID 拼写错误或不在支持列表 | 区分大小写核对模型 ID |
| `403 AccessDenied.Unpurchased` | 该模型仅团队版支持 | 换模型或改用团队版 |
| `400 Range of input length...` | 超出上下文长度 | 新建会话或压缩上下文 |
| `400 Unexpected item type in content` | 向纯文本模型传入图像 | 换支持该模态的模型 |

排查顺序：Key 前缀与 Base URL → 模型 ID 是否在支持列表 → 控制台额度是否用尽 → 区分额度、限流、并发、鉴权四类错误。更多细节见 [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md)。

## 来源文档

- [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)
- [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md)
- [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)
- [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md)


