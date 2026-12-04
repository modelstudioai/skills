# token plan guide

Token Plan 是阿里云百炼的模型订阅服务，以 Credits 统一计量，通过专属 API Key（`sk-sp-`）在兼容 OpenAI / Anthropic 协议的编程与智能体工具中交互式调用。本页汇总接入方式、关键参数、额度计费规则与使用限制，供开发者快速接入和排查问题。详细规则以 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md) 及其子文档为准。

## 支持的模型与功能

- **模型范围**：千问、万相、DeepSeek、月之暗面、智谱 AI、MiniMax、HappyHorse、决策模型等。个人版与团队版的模型清单不同，调用前需确认模型 ID 在当前版本的支持列表内，否则返回 `404 model_not_found` 或 `403 AccessDenied.Unpurchased`。
- **协议兼容**：兼容 OpenAI 与 Anthropic 协议，任何支持自定义 Base URL + API Key 的工具均可接入（Claude Code、Codex、Qwen Code、Qoder、OpenClaw、Hermes Agent、Trae、Cursor、Cline 等）。
- **模型内置工具**：联网搜索、文搜图、图搜图、网页抓取、代码解释器，通过 Responses API 自动触发，**按 Credits 抵扣**。
- **多模态扩展**：图像生成、视频生成、语音合成/识别、实时语音对话使用独立接口，需通过工具的 Skill / Slash Command / Agent 扩展机制接入，不能用文本模型的 Base URL 直接调用。
- **Harness 权益**：个人版 Standard / Pro 附赠的 AgentStudio 工具额度，使用百炼通用 API Key（`sk-`）调用，独立计量，**不占用 Credits**。

> **注意**：[用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md) 的计费示例使用 `qwen3.6-plus`、`qwen3.8-flash/max`，而 [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) 的思考参数章节以 `qwen4-max`、`qwen3.7-max/plus` 为例。模型 ID 会随版本迭代变化，示例仅供参考，实际以控制台支持列表为准。

## 关键参数

### 凭证与 Base URL

三套计费体系的 Key 与 Base URL 相互隔离，必须配套使用：

| 计费模式 | API Key 前缀 | Base URL |
| --- | --- | --- |
| Token Plan | `sk-sp-` | Token Plan 专属 Base URL |
| Coding Plan | Coding Plan Key | `https://coding.dashscope.aliyuncs.com/v1` |
| 按量付费 | `sk-` | `https://dashscope.aliyuncs.com/compatible-mode/v1` |

误用 `dashscope.aliyuncs.com` 或 Coding Plan 的 Key 会导致鉴权失败或产生按量费用，且**已产生的按量费用无法用 Credits 事后抵扣或退款**。

### 思考 / 推理参数

Token Plan 本身不提供统一的"推理等级"开关，是否可设置取决于模型与客户端：

| 参数 | 说明 |
| --- | --- |
| `enable_thinking` | 开启 / 关闭思考（混合思考模型） |
| `reasoning_effort` | 推理力度。以 qwen4-max 为例：`minimal`/`low` → `low`，`medium`/`high` → `high`，`xhigh`/`max` → `xhigh`，`none` 关闭思考 |
| `thinking_budget` | 思考长度上限，取值 1–262144 |

- qwen4-max **不能同时设置** `reasoning_effort` 和 `thinking_budget`。
- `auto` 模型不支持 `thinking_budget`（OpenAI 兼容）和 `thinking.budget_tokens`（Anthropic 兼容），需先固定到具体模型。
- 工具未暴露该设置项时，无法从 Token Plan 侧额外开启。

## 使用方式

### 1. 购买与获取 Key

在百炼控制台购买套餐并生成 API Key。Key **仅在生成时完整显示一次**，需妥善保存。

### 2. CLI 一键接入

```bash
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent claude-code --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

`--agent` 可替换为 `codex`、`qwen-code`、`openclaw`、`hermes` 等。其他工具按各自指南手动配置 Base URL 与 Key，参见 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md) 的接入章节。

### 3. RAM 子账号授权

主账号需为子账号完成三项授权后才能使用：

1. Token Plan 权限：`AliyunTokenPlanReadOnlyAccess` 或 `AliyunTokenPlanFullAccess`
2. 费用中心权限：`AliyunBSSReadOnlyAccess` 或 `AliyunBSSFullAccess`
3. 百炼控制台账号管理页面分配管理员或订阅套餐权限

RAM 授权决定"谁能管理订阅"，团队版还需分配坐席才能获得 API Key。子账号无需单独实名认证。

> **注意**：[权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) 中费用中心权限为"只读或管理二选一"，而 [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) 表述为"个人版 `AliyunBSSReadOnlyAccess`、团队版 `AliyunBSSFullAccess`"。建议按版本区分授予；若**我的订阅**页面为空，优先补齐费用中心权限。

## 额度与计费

### Credits 计量

Credits 不等于 Token。单次请求消耗由输入 Token、缓存 Token、输出 Token 与模型单价共同决定。示例（团队版 `qwen3.6-plus`）：

| Token 类型 | 数量 | Credits |
| --- | --- | --- |
| 输入 | 8,349 | 1.67 |
| 缓存 | 40,794 | 0.82 |
| 输出 | 573 | 0.69 |
| 合计 | — | ≈ 3.18 |

系统提示词、工具 Schema、多轮历史、工具调用参数与返回、推理内容均计入 Credits，因此第三方工具（如 Claude Code）显示的 Token 数通常低于控制台统计。

### 抵扣顺序与重置

1. 当前订阅月套餐额度（团队版为当前坐席月度额度）
2. 用量包额度（团队版为共享用量包，多个包时优先扣最近到期的）
3. 全部用尽后调用被阻断，**不会自动转按量计费**

额度按订阅月重置（重置日取决于订阅日期，非每月 1 日），**未用完不结转**。续费只延长有效期，不增加当期额度。

### 升级额度公式

```text
升级后当期总额度 = 升级前实际有效额度 + 新增额度
新增额度 = 剩余秒数 ÷ 2,592,000 × (新档月额度 − 旧档月额度)   # 向上取整
补差金额 = (新档价格 − 旧档价格) × 剩余秒数 ÷ 2,592,000
```

- 剩余秒数从**订单创建时间**起算，与支付时间无关；但新额度支付完成后才生效。
- 分母固定 30 天，31 天周期折算可能 >100%，28 天略低，额度与收费同比例，非误差。
- 升级不重置周期、已用 Credits 不清零，因此已用百分比会下降；新档满额从下一周期生效。
- 多次升级逐次叠加；包季/包年只补当前周期，未来周期按新档满额发放。
- 不支持降配。

### 降低消耗

- 压缩历史或新开对话；简单任务关闭思考。
- 非复杂任务改用轻量模型；减少不必要的工具 / MCP 调用与多 Agent 并行。
- 利用缓存命中（单价低于普通输入 Token）。
- 视频等异步多模态任务完成后统一结算，集中提交易触顶，先用短时长、低分辨率试跑。
- 每晚 22:00–次日 08:00 部分模型有 Credits 折扣，具体模型与有效期见版本支持列表。

## 限制与注意事项

### 使用范围（合规红线）

- **仅限编程工具与智能体工具中的交互式使用**，禁止用于自动化脚本、应用后端、批量/定时任务等非交互场景。违规可能导致订阅暂停或 API Key 封禁。
- API Key 仅限订阅人本人使用，可配置到本人多台设备，**不可共享或公开**。重置 Key 后旧 Key 立即失效，需在所有设备更新。
- 同一实名主体限购一份个人版 + 一份团队版，可同时持有，额度独立不共享，Key 不可混用，个人版不支持转为团队版坐席。团队版最多 1,000 个坐席。

> **注意**：[权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) 将"仅限交互式使用"约束于 Token Plan 整体，而 FAQ 的表述仅针对个人版。团队版接入前建议以最新官方条款确认自动化场景边界。

### 并发与限流

| 个人版档位 | 建议并发 |
| --- | --- |
| Lite | 1–2 个 Agent |
| Essential | 2–3 个 Agent |
| Standard | 3–4 个 Agent |
| Pro | 6–8 个 Agent |

TPM/RPM 阈值随整体负载动态调整，**不支持提升**。个人版高峰期可能排队；团队版不排队但同样存在动态并发上限。

### 数据与退订

- 个人版：使用期间模型输入与生成内容用于服务改进与模型优化；团队版：不使用对话数据训练模型。
- 个人版暂不支持退订，可到期不续费；团队版可按坐席退订，**已有用量消耗的坐席不可退订**，退款 1–3 个工作日原路退回。
- 套餐本身不含试用额度或赠送 Token；平台侧的模型免费额度与 Token Plan 额度相互独立。

## 常见报错速查

| 报错 | 原因 | 处理 |
| --- | --- | --- |
| `429 insufficient_quota` | 套餐与用量包额度用尽 | 等待重置 / 升级 / 购买用量包 |
| `429 Requests rate limit exceeded` | 请求过密或并发超限 | 等约 1 分钟重试，降频减并发 |
| `401 InvalidApiKey` | 未携带 Key、Key 不完整、误用按量或 Coding Plan Key、订阅过期 | 核对 `sk-sp-` 前缀与完整性 |
| `401 Incorrect API key provided` / `invalid access token` | Base URL 误用通用或 Coding Plan 地址 | 换回 Token Plan Base URL |
| `404 model_not_found` | 模型 ID 拼写错误或不在支持列表 | 区分大小写核对模型 ID |
| `403 AccessDenied.Unpurchased` | 该模型仅团队版支持 | 换模型或使用团队版 |
| `400 Range of input length...` | 超出上下文长度 | 新建会话或压缩上下文 |
| `400 Unexpected item type in content` | 向纯文本模型传入图像 | 换支持该模态的模型 |
| `502 Bad Gateway` | 服务端偶发异常 | 稍后重试 |

**排查顺序**：Key 前缀与 Base URL 是否配套 → 模型 ID 是否在当前版本支持列表 → 控制台额度是否用尽 → 区分 `insufficient_quota` / 限流 / 鉴权错误。用量为 0 但确有调用时，重点检查是否误用了 `sk-` 通用 Key 而走了按量计费。

## 来源文档

- [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)
- [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)
- [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md)
- [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md)


