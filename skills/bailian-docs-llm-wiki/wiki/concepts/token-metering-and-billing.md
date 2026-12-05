# Token 计量与计费体系

Token 是百炼平台对模型输入输出进行计量的基本单位，平台的费用结算围绕「Token 用量 × 单价」展开，并在此之上叠加 Credits、请求次数、容量时长等多种计量口径。理解 Token 如何被统计、按什么价格折算、以及哪些机制可以降低成本，是控制调用开销的前提。

## 计量口径：不同场景用不同单位

Token 并非唯一计量单位，选型时需先确认目标服务按什么维度出账。

| 场景 | 计量单位 | 说明 |
|------|---------|------|
| 文本生成 / 深度思考 / 视觉理解 | Token（输入、输出分别计价） | 主流大语言模型的默认口径 |
| 向量模型、全模态模型 | Token | 同上 |
| 图像生成 | 张 | 不按 Token 折算 |
| 视频生成 | 秒 | 如 `wan3.0-video-prime` 按输入+输出时长之和计费 |
| 语音模型 | 秒 / 字符 / Token | 视具体模型而定 |
| 模型训练 | 训练数据 Token 总数 | 乘以循环次数与训练单价 |
| 吞吐预留 | kTPM × 时长 | 1 kTPM = 1,000 Tokens/分钟 |
| Token Plan | Credits | Credits ≠ Token，由输入/缓存/输出 Token 共同折算 |
| Coding Plan | 请求次数 | 固定月费 + 5 小时/周/月三级次数限额 |
| Agent 运行时 / 沙箱 | 小时、GiB·小时、快照个数 | 与模型 Token 费用独立出账 |

关键提醒：**Agent 类服务的费用是多段叠加的**。Managed Agents 的会话运行时费（0.5 元/小时）不含模型 Token 消耗；Flow Agent 编排本身不收费，但执行路径上每个计费节点的模型调用照常按 Token 计费。估算成本时不能只看模型单价。

## 按量付费下的 Token 计价

### 输入与输出分开定价

标准公式为 `费用 = 输入 Token 数 × 输入单价 + 输出 Token 数 × 输出单价`，单价通常以「元/百万 Token」标示。输出单价普遍高于输入单价（如 qwen4-max 为 10 / 30）。部分模型实行阶梯计费，单价取决于**单次请求的输入 Token 总量**，长上下文会跳档。

### 影响实际单价的因素

- **Batch 调用**：支持 Batch 的模型，输入输出单价均为实时推理的 **50%**。
- **上下文缓存**：缓存命中的输入 Token 按标准输入单价的 **10%** 计费；显式缓存的创建按 **125%** 计费。
- **两者互斥**：Batch 折扣与缓存折扣不能同时生效。
- **地域差异**：海外地域（新加坡、弗吉尼亚、法兰克福等）单价通常高于华北2（北京）。
- **Prime 模式**：TPS 提升 1.5~2 倍，但计费逻辑与标准 API 一致，仍按 Token 计价，只是单价不同。

### 免费额度的边界

新人免费额度按模型独立发放（约 100 万 Token），90 天有效，仅华北2（北京）地域享有，且**只抵扣实时推理费用**——Batch、模型调优、模型部署均不可抵扣。同一模型的不同快照版本（如 `qwen-max` 与 `qwen-max-2026-05-17`）额度互不相通。主账号与 RAM 子账号共享同一模型额度。

「免费额度用完即停」开关默认关闭，开启后额度耗尽返回 HTTP 403（`AllocationQuota.FreeTierOnly`）。生产环境不建议开启，且开关生效存在延迟。

## Credits：订阅制的统一折算单位

Token Plan 用 Credits 屏蔽了不同模型的单价差异，单次消耗由输入 Token、缓存 Token、输出 Token 共同决定，各模型折算比例不同。

抵扣顺序固定为：**当期套餐额度 → 用量包（优先扣最近到期的）→ 阻断调用**。全部用尽后不会自动转按量计费。额度按订阅月重置（非每月 1 日），未用完不结转；升级时新增额度按剩余秒数 ÷ 2,592,000 折算并向上取整。

团队版每个坐席的 Credits 独立计量、不跨坐席共享，超出部分才从共享用量包扣除，管理员可为单个成员设置用量包上限。

降低 Credits 消耗的常用手段：压缩上下文或新开对话、简单任务关闭思考、改用轻量模型（`qwen3.8-flash` 替代 `qwen3.8-max`）、减少不必要的工具调用与多 Agent 并行、利用缓存命中。每晚 22:00–次日 08:00 部分模型有 4~5 折 Credits 折扣。

## 凭证隔离：最容易踩的坑

三套计费体系的 API Key 与 Base URL 必须配套使用，混用会产生无法事后抵扣或退款的独立按量费用。

| 体系 | Key 前缀 | Base URL |
|------|---------|----------|
| Token Plan | `sk-sp-` | Token Plan 专属地址 |
| Coding Plan | `sk-sp-` | `https://coding.dashscope.aliyuncs.com/v1` |
| 按量付费 / Harness | `sk-` | `https://dashscope.aliyuncs.com/compatible-mode/v1` |

通用 `sk-` Key 只能抵扣个人版附赠的 Harness 权益额度，**不能抵扣模型调用额度**。典型报错：`401 invalid access token`（误用通用 Key 或订阅过期）、`403 invalid api-key`（误用通用 Base URL）。

## 用量核对与成本控制

### 查询用量

控制台「费用中心 > 模型用量」按分钟/小时/天/月粒度查看，可按模型、API Key、业务空间、地域、规格（输入/输出/缓存命中、上下文长度、思考模式）分组。注意该页面**仅统计按 Token 后付费的调用**，不含训练、预置吞吐单元、独占吞吐单元的 Token；调用次数则包含这些类型。调用次数约 1 分钟可见，Token 用量与费用可能延迟约 10 分钟。

### 账单 API

`GetBillingOverview`（月度总览）与 `GetBillingTrend`（趋势）支持按 `MAAS_TYPE`、`BASE_MODEL`、`API_KEY_ID`、`WORKSPACE_ID`、`CHARGE_TYPE` 等维度分组筛选，`groupBy` 必须且只能传一个维度，`topNum` 范围 1~20。适合做自动化成本归因。

```http
GET /modelstudio/billing/trend?granularity=DAY&timePeriod.start=2026-08-01&timePeriod.end=2026-08-31&groupBy[0].code=BASE_MODEL&topNum=5
```

### 主动防护

- **预算告警**：按账号/空间/API Key 设月度预算与阈值通知。
- **Token 突增告警**：为「模型调用总 Token 消耗」配置监控规则（如 1 分钟内 > 10,000），及时发现异常调用。
- **溢出策略**：吞吐预留可选「自动溢出」（超出转按量）或「仅使用预留容量」（超出返回 429），后者能硬性封顶成本。
- **节省计划**：承诺月消费换阶梯折扣，最高 5.3 折，适合长期稳定负载。

## 选型速查

| 诉求 | 推荐方案 |
|------|---------|
| 日常实时调用、用量不确定 | 按量后付费 |
| 离线评测、数据标注 | Batch 调用（半价） |
| 长对话、重复前缀 | 上下文缓存（命中部分 1 折） |
| 个人交互式编程/Agent | Token Plan 或 Coding Plan 订阅 |
| 稳定高并发、需吞吐保障 | 吞吐预留（kTPM）或 DTU |
| 微调模型效果验证 | Token 按量部署，不用不计费 |

> 所有单价均为目录价，实际应付金额以控制台账单及适用折扣为准。

## 关联主题页

- [test 1](../guides/test-1.md)
- [agent billing](../guides/agent-billing.md)
- [token plan guide](../guides/token-plan-guide.md)
- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [billing api](../api/billing-api.md)
- [model monitoring](../guides/model-monitoring.md)
- [model high speed inference](../guides/model-high-speed-inference.md)
- [coding plan guide](../guides/coding-plan-guide.md)



