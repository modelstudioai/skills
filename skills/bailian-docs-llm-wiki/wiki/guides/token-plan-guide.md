# token plan guide

Token Plan 是阿里云百炼的模型订阅服务，以 Credits 作为统一计量单位，供开发者在编程工具与智能体工具中交互式调用模型。本页汇总接入方式、关键参数、Credits 计费与额度规则，以及使用限制和常见报错的排查方法。完整入口见 [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md)。

## 支持的模型与功能

- **模型系列**：个人版支持千问、万相、DeepSeek、智谱 AI、HappyHorse 等；团队版在此基础上增加月之暗面、MiniMax 等。具体模型 ID 以控制台支持列表为准，个人版调用仅团队版支持的模型会返回 `403 AccessDenied.Unpurchased`。详见 [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md)。
- **协议兼容**：兼容 OpenAI 与 Anthropic 协议，任何支持自定义 Base URL + API Key 的工具均可接入（Claude Code、Codex、Qwen Code、Qoder、OpenClaw、Hermes Agent、Trae、Grok Build、Cline 等）。
- **模型内置工具**：联网搜索、文搜图、图搜图、网页抓取、代码解释器，通过 Responses API 调用模型时自动触发，**消耗 Credits**。
- **多模态能力**：图像生成、视频生成、语音合成/识别、实时语音对话使用独立接口，需通过工具的 Skill / Slash Command / Agent 扩展机制接入，不能直接用文本模型的 Base URL 调用。
- **Harness 权益**：个人版 Standard、Pro 附赠的 AgentStudio 工具额度，使用百炼通用 API Key（`sk-`）调用，独立计量，**不占用 Credits**，也不参与套餐抵扣顺序。

## 关键参数与凭证

| 项目 | 说明 |
| --- | --- |
| API Key | Token Plan 专属 Key 以 `sk-sp-` 开头，仅在生成时完整显示一次；`sk-` 通用 Key 只用于 Harness 权益 |
| Base URL | 必须使用 Token Plan 专用地址，与 Key 配套；不可用 `dashscope.aliyuncs.com` 或 Coding Plan 地址 |
| `--model` | CLI 接入时可填 `auto` 或具体模型 ID |
| `--region` | 示例为 `cn-beijing` |
| `enable_thinking` | 开启/关闭混合思考模型的思考模式 |
| `reasoning_effort` | 推理力度。以 qwen4-max 为例：`minimal`/`low`→`low`，`medium`/`high`→`high`，`xhigh`/`max`→`xhigh`，`none` 关闭思考 |
| `thinking_budget` | 思考长度上限，取值 1–262144 |

约束：

- qwen4-max **不能同时**设置 `reasoning_effort` 和 `thinking_budget`。
- `auto` 模型不支持 `thinking_budget`（OpenAI 兼容）与 `thinking.budget_tokens`（Anthropic 兼容），需先固定到具体推理模型。
- 工具是否暴露"思考等级"开关由客户端决定，Token Plan 侧无法额外开启。

## 使用方式

### 1. 购买与获取 Key

在百炼控制台购买套餐并生成 `sk-sp-` API Key。个人版按档位订阅，团队版按坐席订阅（最多 1,000 坐席），两者可同时持有、独立计费、额度不共享，Key 不可混用。

### 2. CLI 一键接入

以 Claude Code 为例，其他 Agent 只需替换 `--agent` 取值（`codex`、`qwen-code`、`openclaw`、`hermes`）：

```bash
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent claude-code --region cn-beijing \
  --api-key $TOKEN_PLAN_API_KEY --model auto
```

命令与工具清单见 [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md)。

### 3. RAM 子账号授权

主账号需为子账号授予三类权限：`AliyunTokenPlanReadOnlyAccess` / `AliyunTokenPlanFullAccess`、费用中心 `AliyunBSSReadOnlyAccess` / `AliyunBSSFullAccess`、百炼控制台账号管理（管理员或订阅套餐权限）。子账号无需单独实名认证；缺少费用中心权限时"我的订阅"页面会显示为空。RAM 授权决定管理权限，团队版成员还需分配坐席才能获得 API Key。详见 [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md)。

> **注意**：关于费用中心策略，[权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) 描述为"只读或管理二选一"，而 [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) 明确"个人版 `AliyunBSSReadOnlyAccess`、团队版 `AliyunBSSFullAccess`"。管理团队版时按后者授予 FullAccess 更稳妥。

> **注意**：概览中的 Harness 本地配置提示词让工具读取 `bl config show` 里的 `api_key` 作为 MCP 请求头的 Bearer Token，而 Harness 权益要求使用百炼通用 `sk-` Key。若配置文件中存的是 `sk-sp-` Key，需替换为通用 Key，否则 Harness 调用无法正确计入权益额度。

## Credits 计费与额度

### 计量与抵扣

Credits 不等于 Token，单次消耗由输入 Token、缓存 Token、输出 Token 与模型单价共同决定。示例（`qwen3.6-plus`）：输入 8,349 Token → 1.67 Credits，缓存 40,794 Token → 0.82 Credits，输出 573 Token → 0.69 Credits，合计约 3.18 Credits。

抵扣顺序：

1. 当前订阅月套餐额度（团队版为当前坐席月度额度）；
2. 用量包额度（团队版为共享用量包，多个包时优先扣最近到期的）；
3. 全部用尽后调用被阻断，**不会自动转按量计费**。

免费额度、资源包、节省计划、账户余额属于按量计费体系，与 Token Plan 额度相互独立。规则详见 [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md)。

### 重置与升级

- 额度按**订阅月**重置（取决于订阅日期，不是每月 1 日），未用完不结转。
- 续费只延长有效期，不增加当期额度；不支持降配；个人版暂不支持退订，团队版可按坐席退订（已产生消耗的坐席不可退）。
- 升级不重置周期、已用 Credits 不清零：

```text
升级后当期总额度 = 升级前实际有效额度 + 新增额度
新增额度 = 剩余秒数 ÷ 2,592,000 × (新档月额度 − 旧档月额度)   # 向上取整
补差金额 = (新档价格 − 旧档价格) × 剩余秒数 ÷ 2,592,000
```

剩余秒数从**订单创建时间**起算（与支付时间无关，但新额度支付后才生效）。分母固定 30 天，因此 31 天周期折算可能超 100%、28 天略低，额度与收费同比例，属正常规则。多次升级逐次叠加；包季/包年只对当前周期补差，未来周期按新档满额发放。

### 降低消耗

压缩历史或新开会话、简单任务关闭思考、非复杂任务改用轻量模型（如 `qwen3.8-flash` 替代 `qwen3.8-max`）、减少不必要的工具/MCP/多 Agent 并行、利用缓存命中。部分模型在每晚 22:00–次日 08:00 有 Credits 折扣。视频等异步多模态任务在完成后统一结算，集中提交容易快速触顶，建议先用短时长、低分辨率试跑。

## 限制与注意事项

- **使用范围**：仅限编程工具与智能体工具中的**交互式**调用，禁止自动化脚本、应用后端、非交互式批量调用。违规可能导致订阅暂停或 Key 封禁。
- **单人使用**：个人版 Key 可配置到本人多台设备，但不可共享或公开泄露；多人协作请使用团队版。重置 Key 后旧 Key 立即失效，需在所有设备更新。
- **并发建议**（个人版）：Lite 1–2、Essential 2–3、Standard 3–4、Pro 6–8 个 Agent。团队版也有并发上限，由平台按负载动态调整。
- **限流**：TPM/RPM 阈值动态调整，**不支持提升**；个人版高峰期可能排队，团队版基于多租户隔离不排队。
- **数据政策**：个人版使用期间的模型输入与生成内容会用于服务改进与模型优化；团队版不使用对话数据训练模型。
- **无试用额度**：套餐本身不含免费试用或赠送 Token；平台侧的模型免费额度独立于套餐。
- **统计口径差异**：第三方工具（如 Claude Code）显示的 Token 数通常低于控制台，因为系统提示词、工具 Schema、多轮历史、工具返回结果、推理内容等均计入 Credits 但不在工具中展示。

## 常见报错排查

排查顺序：Key 前缀是否 `sk-sp-` → Base URL 是否配套 → 模型 ID 是否在支持列表 → 控制台额度是否用尽 → 区分报错类型。

| 报错 | 原因 | 处理 |
| --- | --- | --- |
| `429 insufficient_quota` | 套餐与用量包额度用尽 | 等待重置、升级、购买用量包 |
| `429 Requests rate limit exceeded` | 请求过密或并发超限 | 降频、减并发、稍后重试 |
| `401 InvalidApiKey` / `Incorrect API key provided` | Key 缺失/不完整、误用按量或 Coding Plan Key、误用通用 Base URL | 检查 Key 与 Base URL 配套 |
| `404 model_not_found` | 模型名拼写错误或不在支持列表 | 模型 ID 区分大小写 |
| `403 AccessDenied.Unpurchased` | 该模型仅团队版支持 | 换模型或使用团队版 |
| `400 Range of input length...` | 超出上下文长度 | 新建会话或压缩上下文 |
| `400 Unexpected item type in content` | 向纯文本模型传入图像 | 换支持该模态的模型 |
| `502 Bad Gateway` | 服务端偶发异常 | 稍后重试 |

若出现"用量为 0 但仍在扣费"或意外按量扣费，通常是误用了 `sk-` 通用 Key 或通用 Base URL；已产生的按量费用无法用 Credits 事后抵扣或退款，需立即修正配置。

## 来源文档

- [用量与额度](../../raw/token-plan-user-guide/token-plan-guide/token-plan-usage-quota.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-usage-quota)
- [开始使用](../../raw/token-plan-user-guide/token-plan-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-guide)
- [Token Plan 概览](../../raw/token-plan-user-guide/token-plan-guide/token-plan-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-overview)
- [权限与使用规范](../../raw/token-plan-user-guide/token-plan-guide/token-plan-permissions-and-usage.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-permissions-and-usage)
- [Token Plan 常见问题](../../raw/token-plan-user-guide/token-plan-guide/token-plan-faq.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-faq)


