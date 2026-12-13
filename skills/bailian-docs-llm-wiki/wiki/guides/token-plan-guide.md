# token plan guide

Token Plan 是阿里云百炼的 AI 模型订阅服务，以 **Credits** 作为统一计量单位，通过专属 API Key（`sk-sp-` 开头）在兼容 OpenAI / Anthropic 协议的编程与智能体工具中交互式使用。它与百炼按量计费体系（免费额度、资源包、节省计划、账户余额）完全独立，额度用尽后调用被阻断而不会自动转为按量计费。本文汇总模型支持、关键参数、接入方式、额度规则与使用限制，便于开发者快速接入并排查问题。

## 支持的模型与能力

| 版本 | 支持的模型系列 |
| --- | --- |
| 个人版 | 千问、万相、DeepSeek、智谱 AI、HappyHorse 等 |
| 团队版 | 千问、万相、DeepSeek、月之暗面、智谱 AI、MiniMax、HappyHorse 等 |

- 完整模型 ID 列表以控制台「个人版 / 团队版支持的模型」页面为准；调用仅团队版支持的模型会返回 `403 AccessDenied.Unpurchased`。
- **模型内置工具**：联网搜索、文搜图、图搜图、网页抓取、代码解释器，通过 Responses API 调用模型时自动触发，按 Credits 抵扣，个人版与团队版均支持。
- **多模态能力**：图像生成、视频生成、语音合成 / 识别、实时语音对话使用独立接口，不能通过文本模型的 Base URL 直接调用，需借助工具的 Skill、Slash Command 或 Agent 扩展机制接入。
- **Harness 权益**：个人版 Standard / Pro 套餐附赠的 AgentStudio 工具额度与折扣，独立计量，**不占用 Credits**，使用百炼通用 API Key（`sk-`）调用。
- **夜间折扣**：个人版与团队版在每晚 22:00 – 次日 08:00 对部分模型提供 Credits 折扣，具体模型与有效期见控制台。

模型与工具清单详见 [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) 与 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)。

> **注意**：原始文档中出现的模型 ID 版本号不一致（如 `qwen3.6-plus`、`qwen3.8-max`、`qwen3.8-flash`、`qwen4-max`、`qwen3.7-plus` 混用），示例仅用于说明计费与参数逻辑，实际可用模型 ID 请以控制台支持列表为准。

## 关键参数

### 凭证与 Base URL

三套计费体系的 Key 与 Base URL 相互隔离，必须配套使用：

| 体系 | API Key | Base URL |
| --- | --- | --- |
| Token Plan | `sk-sp-` 开头 | Token Plan 专属 Base URL |
| Coding Plan | Coding Plan Key | `https://coding.dashscope.aliyuncs.com/v1` |
| 按量付费 / Harness | 百炼通用 Key（`sk-`） | `dashscope.aliyuncs.com` |

- Token Plan API Key 只在生成时完整显示一次；重置后旧 Key 立即失效，需在所有设备更新。
- 个人版与团队版各自生成独立 Key，不可混用，系统按 Key 自动识别套餐。
- 续费、到期后重新购买、退订坐席后重新购买均不改变已分配坐席的 Key。

> **注意**：原始文档未给出 Token Plan Base URL 的具体域名，请从控制台订阅页面或对应工具接入指南获取，切勿沿用 `dashscope.aliyuncs.com`。

### 思考 / 推理参数

Token Plan 本身不提供统一的「推理等级」开关，是否可设置取决于模型与客户端：

| 参数 | 说明 |
| --- | --- |
| `enable_thinking` | 开启 / 关闭思考（混合思考模型） |
| `reasoning_effort` | 推理力度。以 `qwen4-max` 为例：`minimal`/`low` → `low`，`medium`/`high` → `high`，`xhigh`/`max` → `xhigh`，`none` 关闭思考 |
| `thinking_budget` | 思考长度上限，取值 1–262144 |

- `qwen4-max` 不能同时设置 `reasoning_effort` 与 `thinking_budget`。
- `auto` 模型不支持 `thinking_budget`（OpenAI 兼容）和 `thinking.budget_tokens`（Anthropic 兼容），需固定到具体推理模型后再设置。
- 客户端未暴露该选项时，无法从 Token Plan 侧额外开启。

### Credits 计量

Credits ≠ Token。单次请求消耗由输入 Token、缓存 Token、输出 Token 与模型单价共同决定。示例（团队版 `qwen3.6-plus`）：

| Token 类型 | 数量 | 消耗 Credits |
| --- | --- | --- |
| 输入 | 8,349 | 1.67 |
| 缓存 | 40,794 | 0.82 |
| 输出 | 573 | 0.69 |
| 合计 | — | 约 3.18 |

影响因素：模型单价、上下文长度、思考模式、工具 / MCP / 子任务调用次数、缓存命中率。视频等多模态任务单价更高且随时长与分辨率上升，异步任务在完成后统一结算。完整规则见 [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)。

## 使用方式

### 快速接入

购买套餐并在控制台获取 API Key 后，用百炼 CLI 一键配置目标 Agent（支持 `claude-code`、`codex`、`qwen-code`、`openclaw`、`hermes` 等）：

```bash
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent claude-code --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

其他工具（Qoder、Trae、DeepSeek Harness、WorkBuddy 等）只要支持自定义 Base URL 与 API Key 即可接入，配置方式见 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)。

### Harness 工具接入

个人版 Standard / Pro 可通过 MCP（HTTP Streamable，请求头 `Authorization: Bearer ${DASHSCOPE_API_KEY}`）直连图像生成、视频生成、代码解释器、联网搜索增强版、网页解析、垂类搜索、语音合成 / 识别等服务；RAG 知识库、Memory 记忆库、Managed Agent 则通过 `bl knowledge` / `bl memory` / `bl managed-agent` 系列命令或直接调用 API 使用。

> **注意**：Harness MCP 服务地址位于 `dashscope.aliyuncs.com` 且使用 `sk-` Key，这与「模型调用误用 `dashscope.aliyuncs.com` 会导致按量计费」并不冲突——两者属于不同计费通道，请勿把 Harness 的域名与 Key 用于模型调用，反之亦然。

### 额度规则

**抵扣顺序**

1. 当前订阅月套餐额度（团队版为当前坐席月度额度）；
2. 用尽后抵扣用量包（团队版为共享用量包，多包时优先抵扣最近到期的）；
3. 全部用尽则阻断调用，不自动转按量计费。Harness 权益不参与该顺序。

**重置与结转**：按订阅月自动重置为档位满额，重置时间取决于订阅日期而非每月 1 日；未用完额度不结转。续费只延长有效期，不增加当期额度。

**升级折算**（不重置周期、已用 Credits 不清零）：

```text
升级后当期总额度 = 升级前实际有效额度 + 当期新增额度
当期新增额度 = 剩余秒数 ÷ 2,592,000 × (新档月额度 − 旧档月额度)   # 向上取整
升级补差金额 = (新档价格 − 旧档价格) × 剩余秒数 ÷ 2,592,000
```

- 剩余秒数从**订单创建时间**起算，与支付时间无关；延迟支付不减少额度，但新额度支付完成后才生效。
- 分母固定 30 天（2,592,000 秒），31 天周期折算比例可能 >100%，28 天略低，额度与收费同比例折算。
- 多次升级以上一次升级后的实际有效额度为基数逐次叠加；包季 / 包年只补当前周期，未来周期按新档满额发放。
- 已用百分比 = 已用 Credits ÷ 当期总额度，升级后分母变大，百分比下降属正常现象。

**查看用量**：个人版在控制台「个人版用量详情」，团队管理员在「团队用量分析」按坐席查看（不跨坐席合并）。

### 降低消耗的实践

- 压缩历史消息或新开对话；简单任务关闭思考模式。
- 非复杂任务改用轻量模型；减少不必要的工具 / MCP 调用与多 Agent 并行。
- 重复内容利用缓存（缓存 Token 单价低于正常输入）。
- 多模态任务先用短时长、低分辨率试跑，再据用量分析估算成本。

## 限制与注意事项

### 使用范围（合规红线）

- **仅限在编程工具和智能体工具中交互式使用**，禁止用于自动化脚本、自定义应用后端或任何非交互式批量调用。违规可能导致订阅暂停或 API Key 封禁，详见 [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md)。
- 个人版限单人使用，不可多人共用账号或 Key；同一 Key 可配置在本人多台设备上。多人协作请使用团队版。
- 同一实名认证主体限购一份个人版和一份团队版，可同时持有、独立计费、额度不共享；团队版最多 1,000 个坐席。
- 个人版不支持升级 / 更换为团队版坐席，也不支持降配；个人版暂不支持退订，团队版可按坐席退订（已产生用量的坐席不可退）。

### 数据使用政策

| 版本 | 规则 |
| --- | --- |
| 个人版 | 使用期间模型输入与生成内容用于服务改进与模型优化；停止使用可终止后续授权，不涵盖已授权数据 |
| 团队版 | 不使用对话数据训练模型 |

### 权限

RAM 子账号需主账号授予：Token Plan 权限（`AliyunTokenPlanReadOnlyAccess` / `AliyunTokenPlanFullAccess`）、费用中心权限（`AliyunBSSReadOnlyAccess` / `AliyunBSSFullAccess`）、百炼控制台账号管理权限。缺少费用中心权限时「我的订阅」页面可能为空。RAM 授权决定谁能管理订阅，坐席分配决定谁能调用模型，两者独立。

> **注意**：[Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) 中按版本区分费用中心策略（个人版只读、团队版读写），而 [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) 给出只读 / 管理两档可选。以「按需最小授权」为准：仅查看用只读策略，涉及购买 / 退订等管理操作需 Full 策略。

### 并发与限流

| 个人版档位 | 建议并发 |
| --- | --- |
| Lite | 1–2 个 Agent |
| Essential | 2–3 个 Agent |
| Standard | 3–4 个 Agent |
| Pro | 6–8 个 Agent |

TPM / RPM 阈值随整体负载动态调整，**不支持提升**。个人版高峰期可能排队。

> **注意**：FAQ 一处称团队版「基于多租户隔离架构，调用高峰期间不排队」，另一处明确「团队版存在并发限制，平台动态调整上限」。「不排队」不等于无并发上限，团队版同样需处理并发受限后的重试。

### 常见报错速查

| 报错 | 原因 | 处理 |
| --- | --- | --- |
| `429 insufficient_quota` | 套餐 / 用量包额度用尽 | 等待重置、升级、购买用量包 |
| `429 Requests rate limit exceeded` | 请求过密或并发超限 | 降频、减少并发、稍后重试 |
| `401 InvalidApiKey` | 未携带 Key、误用按量 / Coding Plan Key、订阅过期、Key 不完整 | 确认 `sk-sp-` 前缀且完整无空格 |
| `401 Incorrect API key provided` / `invalid access token` | 误用百炼通用或 Coding Plan Base URL | 换用 Token Plan Base URL |
| `404 model_not_found` | 模型 ID 拼写错误或不在支持列表 | 核对大小写与模型 ID |
| `403 AccessDenied.Unpurchased` | 该模型仅团队版支持 | 换模型或使用团队版 |
| `400 Range of input length...` | 超出上下文长度 | 新建会话或压缩上下文 |
| `400 Unexpected item type in content` | 向纯文本模型传入图像 | 换支持该模态的模型 |
| `502 Bad Gateway` | 服务端偶发异常 | 稍后重试 |

排查顺序：Key 前缀与 Base URL → 模型 ID 是否在支持列表 → 控制台额度是否用尽 → 区分 `insufficient_quota` / 限流 / 鉴权错误。

### 用量异常

- **第三方工具统计偏低**：工具只显示模型输入输出 Token，控制台还计入系统提示词、工具 Schema、多轮历史、工具参数与返回、推理内容等隐藏消耗，且不同模型单价不同。
- **仍产生按量扣费**：多为开通前的调用，或未使用 `sk-sp-` Key 与 Token Plan Base URL。已产生的按量费用无法用 Credits 事后抵扣或退款。
- **用量显示为 0 但有调用**：可能尚未产生实际消耗，或误用了非 Token Plan Key（此时会走按量计费）。

> **注意**：[用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md) 一方面说明通用 `sk-` Key「不能用于抵扣模型调用额度」，另一方面在排查章节提示误用 `sk-` Key 会「产生按量计费」。准确理解是：`sk-` Key 无法抵扣 Token Plan 额度，但仍可走百炼按量计费通道产生真实费用，因此务必区分两类 Key。

## 来源文档

- [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-usage-quota)
- [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-overview)
- [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-guide)
- [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-faq)
- [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-permissions-and-usage)


