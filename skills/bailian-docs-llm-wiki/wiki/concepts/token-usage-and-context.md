# Token 计量与上下文长度

Token 是百炼平台模型处理文本的最小单位，也是计费、限流与用量统计的核心量纲；上下文长度（context window）指单次请求可容纳的 Token 上限，决定了模型能"记住"多少输入、能生成多长输出，并直接影响单价档位与吞吐容量换算。

## 一、计量口径

### Token 的分类

一次调用的 Token 消耗通常拆分为以下几类，不同接口暴露的粒度不同：

| 类型 | 常见字段 | 说明 |
| --- | --- | --- |
| 输入 Token | `input_tokens` / `inputTokens` | 提示词、历史消息、工具定义、多模态内容折算后的输入量 |
| 输出 Token | `output_tokens` / `outputTokens` | 模型生成内容；**思考模式下包含「思维链 + 回答」** |
| 总 Token | `total_tokens` / `totalTokens` | 输入 + 输出；任一分量未知时可能为 `null` |
| 缓存读取 | `cache_read_tokens` | 命中上下文缓存的输入 Token |
| 缓存创建 | `cache_creation_tokens` | 显式缓存写入产生的输入 Token |
| 缓存命中率 | `cache_hit_ratio` | `cache_read_tokens / input_tokens`，分母为 0 或未知时为 `null` |

单位换算统一为 **K = 1,000，M = 1,000,000**（如 128K = 128,000），不是 1024 进制。

### 非文本模态

Token 并非唯一量纲。模型用量按收费量纲汇聚：大语言模型、全模态模型、向量模型按 **Token**；图像生成按**张**；视频生成按**秒**；语音模型按**秒、字符或 Token**（视模型而定）。做统一成本看板时需先按量纲分桶，不能直接相加。

## 二、上下文长度的三重作用

1. **能力边界**：决定单次请求可携带的历史消息、文档与工具定义总量。可通过模型管理 API `GET /api/v1/models` 的 `context_window` 参数筛选模型——注意该参数语义为**返回上下文长度严格小于该值的模型**。
2. **计费档位**：文本模型采用阶梯计费，单价由**单次请求的输入 Token 总量**决定；落入哪一档，该请求的**全部 Token**（含输出）都按该档单价结算。长上下文请求可能整体跳档，而非仅超出部分涨价。
3. **容量换算**：吞吐预留（PTU）以 kTPM 计量，容量换算表会给出各模型的「最长输入 Token」，用于把 Token 吞吐折算为预留单元数。

> **口径差异提醒**：`qwen3.7-max-2026-05-20` 在模型调用价格中计费区间标为 `0<Token≤1M`，而吞吐预留容量换算表将其「最长输入 Token」标为 256K。长上下文场景请以控制台模型详情页与实际调用返回为准，不要以价格区间反推可用上下文上限。

## 三、各场景中的使用方式

### 模型调用与计费

- 输入 / 输出 Token **分别计价**，单位为每百万 Token。
- **Batch 调用**：输入、输出单价均为实时推理的 **50%**。
- **上下文缓存**：仅输入 Token 享折扣，显式缓存创建按标准输入单价 **125%**、命中按 **10%** 计费；价格表中的输入单价**不含**缓存单价。
- Batch 折扣与缓存折扣**不能叠加**。
- 同一模型在不同地域、不同服务部署范围下单价不同，选型时需同时确认地域与部署范围。

### 新人免费额度

额度是**输入 + 输出共用**的 Token 总量（通常每模型 100 万 Token），主账号与 RAM 子账号共享，有效期 90 天。不同模型、同一模型的不同快照版本额度相互独立，不会自动切换。不可抵扣 Batch 调用、模型调优、模型部署等。开启「免费额度用完即停」后，额度耗尽返回 `403 AllocationQuota.FreeTierOnly`。

### 模型训练

文本生成模型按训练 Token 计费（每千 Token，最小计费单位 1 token）：

```
训练费用 = (训练数据 Token 总数 + 混合训练数据 Token 总数) × 循环次数 × 训练单价
```

即数据集大小与 epoch 数是训练成本的直接乘数，可在调优控制台底部查看预估费用。

### Token Plan（订阅制）

**Credits ≠ Token**。单次请求消耗的 Credits 由输入 Token、缓存 Token、输出 Token 与模型单价共同决定。参考示例（团队版某 plus 模型）：输入 8,349 Token → 1.67 Credits，缓存 40,794 Token → 0.82 Credits，输出 573 Token → 0.69 Credits，合计约 3.18 Credits。影响因素包括模型单价、上下文长度、思考模式、工具 / MCP / 子任务调用次数与缓存命中率。

### Managed Agents Usage API

`POST /usage/summary` 与 `POST /usage/trend` 返回 `total` / `models` / `tools` 三层用量。Token 相关指标为 `{"value": ..., "unit": "tokens"}` 结构，含 `input_tokens`、`output_tokens`、`total_tokens`、`cache_read_tokens`、`cache_creation_tokens`、`cache_hit_ratio`。**工具明细只有调用次数，不含 Token**；`session` 维度仅汇总接口支持，返回 Session 生命周期累计用量。

### 全妙轻应用 ModelUsage

`2024-08-01` 版本的 `ModelUsage` 结构仅含 `inputTokens`、`outputTokens`、`totalTokens` 三个 `long` 字段，**不含模型名、缓存 Token、思考 Token**。需要按模型或 Token 类型细分统计时，必须在调用侧自行记录。

### 模型监控与用量统计

- 用量页可按**规格**分组，规格维度包含输入/输出/缓存命中、**上下文长度**、思考模式、视频分辨率等影响单价的因素。
- 监控指标提供调用量（Token 总量）、平均单次请求调用量、TPM、单次请求输出 Token 速度 TPS、缓存命中量/命中率、首 Token 延时等。
- Token 用量与费用约延迟 10 分钟可见，调用次数约 1 分钟；**监控与日志数据不作为计费依据**。
- Token 用量仅统计按 Token 后付费的调用，不含模型训练、预置/独占吞吐单元。

### 账单 API

账单接口（GetBillingOverview / GetBillingTrend）返回的是**金额**而非 Token，按 `BASE_MODEL`、`WORKSPACE_ID`、`API_KEY_ID` 等维度聚合。Token 级明细需走用量统计或 Usage API，两者结合才能算出"实际单价"。

## 四、关键参数速查

| 参数 / 字段 | 所在位置 | 说明 |
| --- | --- | --- |
| `context_window` | 模型管理 `GET /api/v1/models` | 筛选上下文长度**严格小于**该值的模型 |
| `max_tokens` | 推理请求 | 输出 Token 上限；Anthropic Messages 协议必传 |
| `enable_thinking` | 推理请求 | 开启/关闭思考，直接影响输出 Token 量 |
| `thinking_budget` | 推理请求 | 思考长度上限，取值 **1–262144** |
| `reasoning_effort` | 推理请求 | 推理力度档位；部分模型不能与 `thinking_budget` 同时设置 |
| `input_tokens` / `output_tokens` / `total_tokens` | 响应 usage | 计费与对账的权威口径 |
| `cache_read_tokens` / `cache_creation_tokens` | 响应 usage / Usage API | 缓存折扣核算依据 |
| TPM / RPM | 模型限流 API | TPM 即每分钟 Token 数，与上下文长度共同决定并发能力 |

约束提醒：`auto` 模型不支持 `thinking_budget`（OpenAI 兼容）与 `thinking.budget_tokens`（Anthropic 兼容），需固定到具体推理模型后再设置。

## 五、开发者实践建议

1. **以服务端返回为准**：不要用本地分词器估算值替代计费口径，本地估算仅用于请求前的预算与截断决策。
2. **流式取末帧**：usage 通常只在最后一个数据块给出，中间帧不要重复累加。
3. **类型与兜底**：Token 字段用 `long` / `int64` 接收；异常、超时或提前终止的调用可能缺失或为 0，累加前判空；反序列化忽略未知字段以兼容后续扩展。
4. **自检关系**：正常情况下 `input + output = total`，可作为解析校验；但含缓存或思考细分时需确认口径是否重叠。
5. **控成本优先级**：优先提高缓存命中率（输入 10% 单价）→ 离线任务走 Batch（50%）→ 收紧 `thinking_budget` / 关闭思考 → 裁剪历史消息避免跨阶梯档位。注意 Batch 与缓存折扣互斥，需按场景二选一。
6. **容量规划**：用 `context_window` 选型时留出输出与思维链预算；TPM 限流下，单请求上下文越长，可并发请求数越少。
7. **对账链路**：调用侧记录 usage → 用量统计核对 Token → 账单 API 核对金额，三层口径不一致时以账单为最终结算依据。

## 关联主题页

- [test 1](../guides/test-1.md)
- [token plan guide](../guides/token-plan-guide.md)
- [managed agents api usage api](../api/managed-agents-api-usage-api.md)
- [agent development api quanmiaolightapp 2024 08 01 struct dir](../guides/agent-development-api-quanmiaolightapp-2024-08-01-struct-dir.md)
- [model management](../api/model-management.md)
- [billing api](../api/billing-api.md)
- [model monitoring](../guides/model-monitoring.md)
- [get started with models](../guides/get-started-with-models.md)


