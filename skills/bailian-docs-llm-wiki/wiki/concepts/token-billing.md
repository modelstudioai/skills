# Token 计量与计费

Token 是百炼平台衡量模型调用规模的基本量纲，也是按量付费的结算依据：一次请求的费用由输入 Token、输出 Token（含思维链）分别乘以对应单价得出。除按 Token 后付费外，平台还提供 Credits 订阅、容量预留（kTPM）、时长/次数等多种计量口径，它们分属不同计费体系，额度互不相通。

## 一、Token 如何被计量

### 1. 输入 / 输出分开计价

- 单位为 **元/百万 Token**，输入与输出单价通常不同（如华北2·北京 `qwen4-max` 输入 10 元、输出 30 元）。
- **思考模式下输出单价涵盖「思维链 + 回答」**，即 `reasoning_content` 也计入输出 Token。控制思考长度是降本的主要手段之一。
- 非文本模型按各自量纲计量：图像按**张**、视频按**秒**（部分模型计费时长 = 输入视频时长 + 输出视频时长）、语音按**秒/字符/Token**。

### 2. 阶梯计费按「单次请求」判定

部分模型按单次请求的输入 Token 总量确定档位，**该请求的全部 Token 均按该档单价结算**。例如输入 100K Token 落在 32K–128K 区间时，整次请求按第二档单价计费，而非分段累加。长上下文场景需据此估算成本。

### 3. 缓存与批量折扣

| 机制 | 折扣效果 | 说明 |
| --- | --- | --- |
| Batch 调用 | 输入/输出均为实时推理的 **50%** | 异步离线作业 |
| 上下文缓存 | 仅输入 Token 享折扣（显式缓存创建约标准输入 125%、命中约 10%） | 隐式缓存自动生效、无法关闭；智能体应用暂不支持显式缓存 |

> **两者不能同时生效。** 同一模型在不同地域（北京、弗吉尼亚、新加坡、法兰克福、东京）单价不同，海外还区分「全球/国际」与本地部署两种价格。

### 4. 影响单价的规格维度

用量统计中的「规格」维度即影响单价的因素：输入/输出/缓存命中、上下文长度档位、思考模式、视频分辨率等。核对费用时应按这些维度下钻，而不是只看总 Token 数。

## 二、不同场景下的使用方式

### 按量后付费（默认）

使用通用 API Key（`sk-` 前缀）+ `https://dashscope.aliyuncs.com/compatible-mode/v1`，按分钟级出账、按月结算。可叠加新人免费额度、资源包、AI 通用型节省计划抵扣。

- **新人免费额度**：每模型独立（通常 100 万 Token），90 天有效，仅华北2（北京），**仅抵扣实时推理**；Batch、调优、部署等均不可抵扣。剩余额度为输入与输出共用的总量。
- **用完即停**：开启后额度耗尽返回 HTTP 403、错误码 `AllocationQuota.FreeTierOnly`；关闭后约需半小时才恢复按量调用，生产环境不建议开启。
- **节省计划**：按 A/B/C 类抵扣，C 类（阿里直供三方模型）1:1 消耗额度但无折扣；额度按动态月发放、当月清零。**扣减以实际出账时间为准（延迟 2~10 分钟）**，提交时有额度不代表出账时仍有额度。

### Token Plan 订阅（Credits 计量）

**Credits ≠ Token**：单次请求消耗由输入 Token、缓存 Token、输出 Token 分别按模型单价折算成 Credits。

| 体系 | API Key | Base URL |
| --- | --- | --- |
| Token Plan | `sk-sp-` | Token Plan 专属 Base URL |
| Coding Plan | Coding Plan Key | `https://coding.dashscope.aliyuncs.com/v1` |
| 按量付费 | `sk-` | `https://dashscope.aliyuncs.com/compatible-mode/v1` |

三套体系**必须配套使用**，免费额度、资源包、节省计划、账户余额均不能抵扣 Token Plan 额度。个人版按订阅月发放 Credits（Lite/Essential/Standard/Pro），未用完不结转；用量包不计入套餐月额度。CLI 需用 `bl config use --name token-plan` 切换到订阅 Profile，普通 Key 不会扣减 Token Plan 额度。

### Agent 与应用编排

编排框架本身不收费，费用由**模型 Token + 运行时长 + 工具/MCP 次数 + 组件用量**叠加而成：

- Managed Agents：会话运行时 0.5 元/小时 + 模型 Token 费 + 工具费 + 沙箱持久化 0.003 元/个·小时。赠送的 10 小时**仅抵扣运行时费，不抵扣 Token 费**。
- Flow Agent：知识库召回的文本切片会**增加模型输入 Token**，间接推高模型费用；智能模式下 AUTO 按统一刊例价计费，与实际路由到的模型无关。
- 工作流应用：按执行路径上所有计费节点求和，未进入路径的节点不计费。

### 高速推理与容量预留

| 方案 | 计量口径 |
| --- | --- |
| Prime 模式 | 仍按 Token 计费，单价高于标准版（如 `glm-5.2-fast-preview` 输入 16 / 输出 56 元/百万 Token） |
| 吞吐预留 | 按 **kTPM × 时长**，不按实际 Token 数 |
| 独占算力（DTU） | 按输入/输出 TPM × 时长，预付费按月 |

吞吐预留的容量扣减按**折算后**消耗计算，而非原始 Token：缓存折算系数（如 0.2 时 30K 命中 Token 只计 6 kTPM）与长输入阶梯系数（如 (32K,256K] 区间按 3x 计入）共同决定实际占用。溢出策略可选「自动溢出」（超出转按量计费）或「仅使用预留容量」（超出返回 429）。

## 三、关键参数与配置

### 影响 Token 消耗的请求参数

| 参数 | 说明 |
| --- | --- |
| `model` | 决定单价与额度归属；不同快照版本（如 `qwen-max` 与 `qwen-max-2026-05-17`）免费额度独立，耗尽后不会自动切换 |
| `enable_thinking` | 开关思考模式，直接影响输出 Token 量 |
| `thinking_budget` | 思考长度上限，1–262144 |
| `reasoning_effort` | 推理力度；`qwen4-max` 不能与 `thinking_budget` 同时设置 |
| 溢出策略 | 吞吐预留场景，控制超容量时转按量还是返回 429 |

`auto` 模型不支持 `thinking_budget` / `thinking.budget_tokens`，需先固定到具体模型才能精确控制思考成本。已下线的预览版 ID（如 `qwen4-max-preview`）会路由至正式版并按正式版计费，**费用可能高于预览期**。

### 账单查询 API

| 接口 | 路径 | 用途 |
| --- | --- | --- |
| GetBillingOverview | `GET /modelstudio/billing/overview` | 按月总览，TopN 分组排名 |
| GetBillingTrend | `GET /modelstudio/billing/trend` | 按 `DAY`/`MONTH` 聚合的趋势 |

常用维度 Code：`MAAS_TYPE`（`inference`/`training`/`model_units`/`capacity_reserved`）、`BASE_MODEL`、`API_KEY_ID`、`WORKSPACE_ID`、`FEE_TYPE`（`billing`/`subscription`）、`CHARGE_TYPE`（`postpaid`/`prepaid`）、`BUSINESS_REGION`。`groupBy` **必须且只能传一个维度**；`topNum` 范围 1–20；`zeroFilter` 默认过滤零金额分组。按 `API_KEY_ID` 或 `WORKSPACE_ID` 分组可实现成本归因。

### 用量核对与告警

- **模型用量**页仅统计**按 Token 后付费**的调用，不含模型训练、预置吞吐单元、独占吞吐单元（但调用次数包含这些）。
- 数据延迟：调用次数约 1 分钟，Token 用量与费用约 10 分钟；批量离线/在线推理不展示调用次数。
- 查询粒度：按分钟最多 1 天、按小时最多 7 天、按天最多 31 天、按月最多 12 个月。
- 推荐为「模型调用总 Token 消耗」配置突增告警控制成本，并设置消费预警阈值兜底节省计划过期风险。

## 四、开发者注意事项

1. **监控与日志不作为计费依据**，对账一律以费用中心账单为准；第三方工具显示的 Token 数

## 关联主题页

- [test 1](../guides/test-1.md)
- [token plan guide](../guides/token-plan-guide.md)
- [token plan personal](../guides/token-plan-personal.md)
- [agent billing](../guides/agent-billing.md)
- [billing api](../api/billing-api.md)
- [model monitoring](../guides/model-monitoring.md)
- [model high speed inference](../guides/model-high-speed-inference.md)
- [support](../guides/support.md)


