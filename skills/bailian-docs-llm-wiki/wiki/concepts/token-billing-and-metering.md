# Token 计量与计费

Token 是百炼平台衡量模型输入输出规模的基本计量单位，也是按量付费、免费额度抵扣和订阅制 Credits 换算的共同基础。理解 Token 的统计口径（输入 / 输出 / 缓存命中）、单价结构和用量查询方式，是估算成本、核对账单和控制预算的前提。

## 计量口径

### 基本构成

一次调用的 Token 消耗由三部分决定：

| 类别 | 说明 | 计费影响 |
|------|------|---------|
| 输入 Token | Prompt、历史上下文、系统指令等 | 按输入单价计费；部分模型按单次请求输入总量落入阶梯价 |
| 输出 Token | 模型生成内容（含思考链） | 按输出单价计费，通常高于输入单价 |
| 缓存命中 Token | 命中上下文缓存的输入部分 | 隐式缓存按标准输入单价 **10%**；显式缓存创建按 **125%** |

Token 切分由后端模型的 tokenizer 决定，**不同模型的 `totalTokens` 不可直接横向对比**。本地估算仅供参考，对账应以服务端返回的用量字段为准。

### 非 Token 计量场景

并非所有能力都按 Token 结算，混合业务需分项核算：

- 图像生成按**张**、视频生成按**秒**、语音模型按**秒 / 字符 / Token**（视模型而定）。
- 向量模型、全模态模型按 Token。
- Agent 运行时按**小时**、沙箱数据保留按 **GiB·小时**或**快照个数·小时**、知识库规格按**运行时长**、ParseX 按**页 / 秒**。
- Coding Plan 按**请求次数**限额，不按 Token 计量。

## 各场景中的使用方式

### 1. 按量后付费推理

默认模式：`费用 = 输入 Token × 输入单价 + 输出 Token × 输出单价`，单价以元/百万 Token 或元/千 Token 标示，注意区分量纲。

影响实际单价的因素：

- **Batch 调用**：输入输出均按实时推理价的 **50%**。
- **上下文缓存**：命中部分按 10%，显式缓存创建按 125%。
- Batch 折扣与缓存折扣**不能叠加**。
- 地域差异：海外地域（新加坡、弗吉尼亚、法兰克福等）通常高于华北2（北京）。

### 2. 新人免费额度

每模型独立发放约 100 万 Token，90 天有效，仅华北2（北京）地域、仅抵扣**实时推理**。Batch、模型调优、模型部署、自定义模型不支持抵扣；同一模型的不同快照版本（如 `qwen-max` 与 `qwen-max-2026-05-17`）额度互不共享；主账号与 RAM 子账号共享同一模型额度。

开启"免费额度用完即停"后，额度耗尽返回 HTTP 403（`AllocationQuota.FreeTierOnly`）。该开关默认关闭，配置生效有延迟，生产环境不建议开启。

### 3. 模型训练

```
训练费用 = (训练数据 Token 总数 + 混合训练数据 Token 总数) × 循环次数 × 训练单价
```

图像/视频模型的"训练 Token 总量"由步数、像素、GPU 系数等推导，`batch_size` 不参与计费。实际消耗以微调任务状态接口返回的 `usage` 字段为准。

### 4. 吞吐预留（PTU）

预购容量后，容量内调用不再按 Token 额外收费，计量单位改为 **kTPM（1 kTPM = 1,000 Tokens/分钟）**：输入起步 200 kTPM（步长 10），输出起步 20 kTPM（步长 1）。此类调用不计入"模型用量"的 Token 统计，但计入调用次数。

### 5. Token Plan（Credits 订阅）

Credits ≠ Token。单次消耗由输入 Token、缓存 Token、输出 Token 共同折算，不同模型换算单价不同。抵扣顺序：

1. 当前订阅月套餐额度（团队版为坐席月度额度）；
2. 用量包（团队版从共享用量包扣，优先扣最近到期的）；
3. 全部用尽后**阻断调用，不会自动转按量计费**。

额度按订阅月重置（非每月 1 日），未用完不结转。降低消耗的常用手段：压缩上下文、简单任务关闭思考、改用轻量模型、减少并行 Agent、利用缓存命中；每晚 22:00–次日 08:00 部分模型有 Credits 折扣。

> **凭证隔离**：Token Plan（`sk-sp-` + 专属 Base URL）、Coding Plan（`sk-sp-` + `coding.dashscope.aliyuncs.com`）、按量付费（`sk-` + `dashscope.aliyuncs.com`）三套体系互不通用。误用通用 Key 产生的按量费用无法事后用 Credits 抵扣或退款。

### 6. Agent 与轻应用

- **Managed Agents**：模型调用费按所调用模型公开标准单独出账，**不含在会话运行时费内**。
- **Flow Agent**：编排本身不收费，按执行路径上各计费节点的模型 Token 消耗求和；智能模式下 AUTO 按统一刊例价计费，与实际路由到的模型无关。
- **全妙轻应用**：文本类按输入+输出 Token 总量计费，视频类为 Token + 视频时长的混合计费，车机问答按次计费。

## 关键参数与数据结构

### ModelUsage（QuanMiaoLightApp 2024-08-01）

| 字段 | 类型 | 说明 |
|------|------|------|
| `inputTokens` | long | 输入 Token 数 |
| `outputTokens` | long | 输出 Token 数 |
| `totalTokens` | long | 总 Token 数（input + output） |

```json
{
  "RequestId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "ModelUsage": { "inputTokens": 951, "outputTokens": 13, "totalTokens": 964 }
}
```

处理要点：

- 用 **int64** 接收，勿用 int32 或浮点数，防止长上下文溢出与精度丢失。
- 流式（SSE）响应通常仅在最后一帧携带完整用量，中间帧可能缺失或为累计值。
- 并非所有接口都返回该结构，跨 API 版本升级前需比对字段差异。

### 思考模式对 Token 消耗的影响

| 参数 | 作用 |
|------|------|
| `enable_thinking` | 开启/关闭思考，直接影响输出 Token 量 |
| `reasoning_effort` | 调整推理力度（如 `minimal`/`low`/`medium`/`high`/`xhigh`） |
| `thinking_budget` | 限制思考长度，范围 1–262144 |

约束示例：`qwen4-max` 不能同时设置 `reasoning_effort` 与 `thinking_budget`；`auto` 模型不支持 `thinking_budget` / `thinking.budget_tokens`，需先固定到具体模型。

## 用量查询与成本监控

### 控制台：模型用量

Token 用量**仅统计按 Token 后付费的调用**，不含训练、预置/独占吞吐单元；调用次数则包含这些类型。

- 时间粒度：分钟（≤1 天）、小时（≤7 天）、天（≤31 天）、月（≤12 个月）。
- 分组维度：模型、API Key、业务空间、地域、服务区域、规格（输入/输出/缓存命中、上下文长度、思考模式）。
- 数据延迟：调用次数约 1 分钟，Token 用量与费用约 10 分钟；批量推理不展示调用次数。
- 仅支持查询 2026 年 9 月及之后的数据，更早数据需从费用中心账单导出。

### 账单 API（版本 2026-02-10）

| 接口 | 路径 | 用途 |
|------|------|------|
| GetBillingOverview | `GET /modelstudio/billing/overview` | 月度总览，按维度聚合 TopN |
| GetBillingTrend | `GET /modelstudio/billing/trend` | 按天/月费用趋势 |

常用维度 Code：`MAAS_TYPE`（`inference`/`training`/`model_units`/`capacity_reserved`）、`BASE_MODEL`、`API_KEY_ID`、`WORKSPACE_ID`、`FEE_TYPE`、`CHARGE_TYPE`、`BUSINESS_REGION`。`groupBy` **必须且只能传一个维度**，`topNum` 范围 1–20。

```http
GET /modelstudio/billing/trend?granularity=DAY&timePeriod.start=2026-08-01&timePeriod.end=2026-08-

## 关联主题页

- [test 1](../guides/test-1.md)
- [agent billing](../guides/agent-billing.md)
- [token plan guide](../guides/token-plan-guide.md)
- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [billing api](../api/billing-api.md)
- [managed agents api usage api](../api/managed-agents-api-usage-api.md)
- [model monitoring](../guides/model-monitoring.md)
- [agent development light application billing document](../guides/agent-development-light-application-billing-document.md)
- [agent development api quanmiaolightapp 2024 08 01 struct dir](../guides/agent-development-api-quanmiaolightapp-2024-08-01-struct-dir.md)
- [coding plan guide](../guides/coding-plan-guide.md)


