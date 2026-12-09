# token plan guide

Token Plan 是阿里云百炼的 AI 模型订阅服务，以 Credits 作为统一计量单位，供开发者在 Claude Code、Codex、Qwen Code、Qoder 等编程与智能体工具中交互式调用模型。它分为个人版（按套餐档位订阅）和团队版（按坐席订阅），两者独立计费、额度不共享。本文汇总接入方式、关键参数、Credits 计费与额度规则，以及使用限制和常见报错排查。

## 版本与支持的模型

| 维度 | 个人版 | 团队版 |
| --- | --- | --- |
| 订阅方式 | 按套餐档位（Lite / Essential / Standard / Pro） | 按坐席，最多 1,000 个坐席 |
| 额度归属 | 账号独享 | 每坐席月度额度 + 共享用量包 |
| 高峰期 | 可能排队等待 | 多租户隔离，高峰不排队 |
| 数据政策 | 输入与生成内容用于服务改进与模型优化 | 不使用对话数据训练模型 |
| Harness 权益 | Standard / Pro 附赠 | 不适用 |

支持千问、万相、DeepSeek、月之暗面、智谱 AI、MiniMax、HappyHorse、决策模型等，**个人版与团队版的模型范围不同**，调用前需确认模型 ID 在当前版本的支持列表内（否则会返回 `403 AccessDenied.Unpurchased`）。完整清单见 [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) 中的模型说明及控制台文档。

除文本模型外，图像生成、视频生成、语音合成/识别、实时语音对话等能力需通过工具的扩展机制（Skill、Slash Command、Agent）接入，不能用文本模型的 Base URL 直接调用。模型内置工具（联网搜索、文搜图、图搜图、网页抓取、代码解释器）通过 Responses API 自动触发，按 Credits 抵扣。

## 凭证与计费边界

三套计费体系的 Key 与 Base URL **相互隔离，必须配套使用**：

- **Token Plan 专属 API Key（`sk-sp-` 开头）**：用于套餐模型调用，抵扣套餐额度和用量包；只在生成时完整显示一次。
- **百炼通用 API Key（`sk-` 开头）**：仅用于抵扣个人版附赠的 Harness 权益额度，**不能抵扣模型调用额度**。
- **Coding Plan Key**：配合 `https://coding.dashscope.aliyuncs.com/v1` 使用。
- 免费额度、资源包、节省计划、账户余额属于按量计费体系，与 Token Plan 额度互不相通。

> **注意**：误用百炼通用地址 `dashscope.aliyuncs.com` 或 Coding Plan 的 Key 调用 Token Plan 模型，会走按量计费而非套餐抵扣，且**已产生的按量费用无法事后用 Credits 抵扣或退款**。开通套餐前发生的调用同样独立计费。

## 接入方式

购买套餐并获取 API Key 后，用百炼 CLI 一条命令完成主流 Agent 的配置：

```bash
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent claude-code --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

`--agent` 可替换为 `codex`、`qwen-code`、`openclaw`、`hermes`。Token Plan 兼容 OpenAI 与 Anthropic 协议，任何支持自定义 Base URL 和 API Key 的工具（Grok Build、Cline、Trae 等）均可接入，详见 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)。

Harness 权益走另一条路径：先 `bl auth login --console` 登录，再把 AgentStudio 的 MCP 服务（图像生成、视频生成、代码解释器、联网搜索增强版、网页解析、垂类搜索、语音合成/识别）以 HTTP Streamable 方式写入本地全局配置，请求头为 `Authorization: Bearer ${DASHSCOPE_API_KEY}`，直连 MCP、不经 CLI 中转。RAG 知识库、Memory 记忆库、Managed Agent 则通过 `bl knowledge` / `bl memory` / `bl managed-agent` 系列命令或直接写代码调用。

## 关键参数

### 思考模式控制

Token Plan 本身不提供统一的"推理等级"开关，是否可调取决于模型与客户端：

| 参数 | 作用 | 说明 |
| --- | --- | --- |
| `enable_thinking` | 开启/关闭思考 | 适用于 qwen4-max、qwen3.8-max、qwen3.8-flash、qwen3.7-max、qwen3.7-plus 等混合思考模型 |
| `reasoning_effort` | 调整推理力度 | qwen4-max：`minimal`/`low` → low，`medium`/`high` → high，`xhigh`/`max` → xhigh，`none` 关闭思考 |
| `thinking_budget` | 限制思考长度 | 取值 1–262144 |

- qwen4-max **不能同时设置** `reasoning_effort` 和 `thinking_budget`。
- `auto` 模型不支持 `thinking_budget`（OpenAI 兼容）和 `thinking.budget_tokens`（Anthropic 兼容），需先固定到具体推理模型。
- 工具未暴露该选项时，无法从 Token Plan 侧额外开启。

### 并发建议

| 档位 | 建议并发 |
| --- | --- |
| Lite | 1–2 个 Agent |
| Essential | 2–3 个 Agent |
| Standard | 3–4 个 Agent |
| Pro | 6–8 个 Agent |

TPM/RPM 限流阈值随整体负载动态调整，**不支持提升**；团队版同样存在动态并发上限。

## Credits 计费与额度规则

Credits 不等于 Token。单次请求消耗由输入 Token、缓存 Token、输出 Token 与模型单价共同决定。以团队版 `qwen3.6-plus` 为例：输入 8,349 Token → 1.67 Credits，缓存 40,794 Token → 0.82 Credits，输出 573 Token → 0.69 Credits，合计约 3.18 Credits。

**抵扣顺序**：

1. 当前订阅月的套餐额度（团队版为当前坐席月度额度）；
2. 用尽后抵扣用量包（团队版走共享用量包，多个包时优先扣最近到期的）；
3. 全部用尽后调用被阻断，**不会自动转按量计费**。

Harness 权益不参与上述顺序，独立计量。

**重置与结转**：额度按订阅月自动重置，重置时间取决于订阅日期而非每月 1 日；当期未用完的额度**不结转**。续费只延长有效期，不增加当期额度。

**升级折算**（升级不重置周期，已用 Credits 不清零）：

```text
升级后当期总额度 = 升级前实际有效额度 + 新增额度
新增额度 = 剩余秒数 ÷ 2,592,000 × (新档月额度 − 旧档月额度)，向上取整
补差金额 = (新档价格 − 旧档价格) × 剩余秒数 ÷ 2,592,000
```

- 剩余秒数从**订单创建时间**起算，与支付时间无关；延迟支付不减少额度，但新额度支付完成后才生效。
- 分母固定 30 天，31 天周期折算比例可能超 100%，28 天略低，属正常规则而非误差。
- 多次升级以上一次升级后的实际有效额度为基数逐次叠加；包季/包年只对当前周期补差，未来周期按新档满额发放。
- 示例：Lite（20,000）在账期剩余 1,695,600 秒时升级到 Essential（45,000），新增 ⌈65.4167% × 25,000⌉ = 16,355，当期总额度 36,355 Credits；下一周期恢复为 45,000 满额。

完整公式、查看入口与异常排查见 [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)。

**降低消耗**：压缩历史消息或新开对话；简单任务关闭思考；非复杂任务改用轻量模型（如 `qwen3.8-flash` 替代 `qwen3.8-max`）；减少不必要的工具/MCP 调用与多 Agent 并行；利用缓存命中。每晚 22:00–次日 08:00 对部分模型有 Credits 折扣。视频等多模态任务按时长与分辨率计价，异步任务完成后统一结算，集中提交容易快速触顶，建议先短时长低分辨率试跑。

## 权限与账号

- 主账号可直接购买；同一实名主体限购一份个人版 + 一份团队版，可同时持有，额度不共享，API Key 不可混用。
- RAM 子账号需主账号授予三类权限：`AliyunTokenPlanReadOnlyAccess` / `AliyunTokenPlanFullAccess`、费用中心 `AliyunBSSReadOnlyAccess`（个人版）或 `AliyunBSSFullAccess`（团队版）、百炼控制台账号管理权限。缺少费用中心权限时"我的订阅"页面会显示为空。
- RAM 授权决定谁能管理订阅，坐席分配决定谁能使用模型，两者独立；团队版成员仍需分配坐席才能拿到 API Key。

详见 [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md)。

## 限制与注意事项

- **仅限交互式使用**：只能在编程工具和智能体工具中交互调用，禁止用于生产自动化服务、批量脚本、后台定时任务、自定义应用后端。违规可能导致订阅暂停或 API Key 封禁。
- **单人使用**：个人版不允许多人共用账号或 Key；同一 Key 可配置到本人多台设备。重置 Key 会使旧 Key 立即失效，建议仅在泄露时重置。
- **不支持降配**，个人版暂不支持退订（到期不续费即可）；团队版可按坐席退订，已有用量消耗的坐席不可退。个人版不能升级或转换为团队版坐席。
- 团队成员无法查看团队订阅、坐席额度和共享用量包余量，需由所有者或管理员查看。
- 套餐本身不含试用额度或赠送 Token；学生代金券不可用于购买。新用户限时价按同一用户（关联账号）判定，仅可享受一次。
- 续费、重新购买不会变更已分配坐席的 API Key，无需重新配置。

> **注意**：第三方工具（如 Claude Code）显示的 Token 用量通常低于百炼控制台。系统提示词、工具 Schema、项目约定、多轮历史、工具调用参数与返回、模型推理内容都计入 Credits 但不在工具中展示，且高价模型相同 Token 数消耗更多 Credits。**实际消耗一律以控制台用量分析为准**。

> **注意**：文档中出现的模型命名并不统一——计费示例使用 `qwen3.6-plus`，降本建议使用 `qwen3.8-flash` / `qwen3.8-max`，思考模式章节则以 `qwen4-max` 为例。这些名称可能对应不同时期的模型版本，接入前请以控制台当前的支持模型列表为准，不要直接照抄示例中的模型 ID。

## 常见报错速查

| 报错 | 原因 | 处理 |
| --- | --- | --- |
| `429 insufficient_quota` | 套餐与用量包额度用尽 | 等待重置、升级套餐/坐席、购买用量包 |
| `429 Requests rate limit exceeded` | 请求过密或并发超限 | 等约 1 分钟重试，精简上下文、降并发 |
| `401 InvalidApiKey` | 未携带 Key、Key 不完整、误用按量/Coding Plan Key、订阅过期 | 确认 `sk-sp-` 前缀且完整无空格 |
| `401 Incorrect API key provided` / `invalid access token` | Base URL 用错（百炼通用或 Coding Plan 地址） | 换成 Token Plan 的 Base URL |
| `404 model_not_found` | 模型 ID 拼写错误或不在支持列表 | 模型名区分大小写，核对支持列表 |
| `403 AccessDenied.Unpurchased` | 该模型仅团队版支持 | 换模型或改用团队版 |
| `400 Range of input length...` | 超出模型上下文长度 | 新建会话或用工具的上下文压缩命令 |
| `400 Unexpected item type in content` | 向纯文本模型传入图像等内容 | 换支持该模态的模型 |
| `502 Bad Gateway` | 服务端偶发异常 | 稍后重试 |

排查顺序：Key 前缀与 Base URL 是否配套 → 模型 ID 是否在当前版本支持列表 → 控制台额度是否用尽 → 区分 `insufficient_quota`、限流还是鉴权错误。若"用量为 0 但仍有调用"，多半是误用了百炼通用 API Key 并产生了按量计费。

## 来源文档

- [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-usage-quota)
- [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-guide)
- [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-overview)
- [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-faq)
- [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-permissions-and-usage)


