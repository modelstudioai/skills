# Token 计费与 Credits

Token 是百炼平台模型调用的基本计量单位，输入与输出分别计价；Credits 则是订阅制服务（Token Plan）的统一计量单位，由 Token 用量按模型单价折算而来。两者对应两套独立的凭证与额度体系：按量后付费走通用 API Key（`sk-`），订阅套餐走专属 API Key（`sk-sp-`），**不可混用**。

## 两套计量体系对照

| 维度 | Token 按量计费 | Credits 订阅计费 |
| --- | --- | --- |
| 计量单位 | Token / 张数 / 时长 | Credits |
| API Key | `sk-xxxxx` | `sk-sp-xxxxx` |
| Base URL | `dashscope.aliyuncs.com` | Token Plan 专用地址 / `coding.dashscope.aliyuncs.com` |
| 结算方式 | 按量后付费，出账到账单 | 预扣套餐额度，用尽即阻断 |
| 额度耗尽行为 | 继续计费（可开启免费额度用完即停返回 403） | 调用被阻断，**不会自动转按量计费** |
| 适用场景 | 应用后端、批量推理、生产集成 | AI 编程工具、智能体工具交互式使用 |

> **注意**：Base URL 填错是最常见的计费事故来源——用 `sk-sp-` Key 配通用地址会鉴权失败，用 `sk-` Key 配订阅地址同样失败；而误用通用地址 + 通用 Key 则会静默走按量计费。

## 场景一：模型调用（Token 按量）

### 阶梯计费

部分模型的单价取决于**单次请求的输入 Token 总量**，且该请求的全部 Token 按命中的那一档单价结算，而非分段累加。例如输入 100K Token 落在 `(32K, 128K]` 区间时，全部按第二档单价计费。设计长上下文请求时需留意跨档带来的价格跳变。

### 折扣叠加规则

| 机制 | 折扣 | 说明 |
| --- | --- | --- |
| Batch 调用 | 实时价的 50% | 输入输出均适用 |
| 上下文缓存命中 | 标准输入价的 10% | 隐式缓存自动生效，无需配置 |
| 显式缓存创建 | 标准输入价的 125% | 创建本身有溢价 |

**Batch 与缓存折扣不可同时生效。** 智能体应用暂不支持显式缓存。

### 训练与吞吐预留

- 训练费用 = 训练数据 Token 总数 × 循环次数 × 训练单价（元/千 Token）。实际消耗以 API 返回的 `usage` 字段为准，GPU 系数随调度动态调整。
- 吞吐预留按 kTPM（1 kTPM = 1,000 Tokens/分钟）购买专属容量，容量内调用不额外收费。长输入按阶梯系数折算容量（如 qwen3.7-flash 超过 32K 的部分按 3 倍系数消耗），缓存命中部分再乘缓存折算系数（如 0.2）。

## 场景二：Token Plan（Credits 订阅）

### Credits 换算

Credits ≠ Token。单次请求消耗由**输入 Token、缓存 Token、输出 Token 与各自模型单价**共同决定，三类 Token 分别折算后求和。团队版 `qwen3.6-plus` 实测示例：

```text
输入   8,349 Token → 1.67 Credits
缓存  40,794 Token → 0.82 Credits
输出     573 Token → 0.69 Credits
合计               ≈ 3.18 Credits
```

可见缓存 Token 的单位成本远低于普通输入 Token，长会话中复用上下文能显著降低 Credits 消耗。

### 抵扣顺序

1. 当前订阅月的套餐额度（团队版为当前坐席月度额度）；
2. 用量包额度（团队版从共享用量包抵扣，多个包时优先扣最近到期的）；
3. 全部用尽 → 调用阻断。

### 额度周期规则

- 按**订阅月**重置，重置日取决于订阅日期而非每月 1 日；未用完额度不结转。
- 续费只延长有效期，不增加当期额度。
- 升级不重置周期、已用 Credits 不清零：

```text
升级后当期总额度 = 升级前实际有效额度 + 新增额度
新增额度 = 剩余秒数 ÷ 2,592,000 × (新档月额度 − 旧档月额度)   # 向上取整
补差金额 = (新档价格 − 旧档价格) × 剩余秒数 ÷ 2,592,000
```

剩余秒数从**订单创建时间**起算。

### 夜间折扣

每晚 22:00 – 次日 08:00，部分模型 Credits 消耗打折：`qwen3.8-max`、`qwen3.8-flash` 享 4 折；DeepSeek 系列（`deepseek-v4-pro-0813`、`deepseek-v4-flash-0731`、`deepseek-v4.1-flash`、`deepseek-v4.1-flash-1017`）享 5 折。适合把批量重构、代码扫描等非实时任务排到夜间执行。

### 内置工具也消耗 Credits

通过 Responses API 调用时自动触发的 `web_search`、`web_search_image`、`image_search`、`web_extractor`、`code_interpreter` 均按 Credits 抵扣，无需单独接入，但需计入成本估算。

## 场景三：Coding Plan（按请求次数，非 Credits）

Coding Plan 虽同属 `sk-sp-` 订阅体系，但**不按 Credits 计量，而按请求次数配额**：

| 周期 | Pro 套餐配额 | 恢复方式 |
| --- | --- | --- |
| 每 5 小时 | 6,000 次 | 滚动恢复，每分钟释放 5 小时前的额度 |
| 每周 | 45,000 次 | 每周一 00:00 UTC+8 重置 |
| 每月 | 90,000 次 | 下一个订阅日 00:00 UTC+8 重置 |

一次提问按实际模型调用次数扣额：简单任务约 5–10 次，复杂任务约 10–30+ 次。因此"提问次数"远小于"配额次数"，估算容量时应按后者。

## 场景四：Agent 与组件（混合计量）

Agent 费用由运行时、模型调用、组件调用三部分独立构成，**只有模型调用部分按 Token/Credits 计量**：

- **Managed Agents**：会话运行时 0.5 元/小时 + 模型调用费（Token 消耗不含在运行时费内）+ 工具/MCP 调用费 + 沙箱持久化 0.003 元/个/小时。赠送的 10 小时免费额度**仅抵扣运行时费**。
- **Flow Agent**：编排本身不收费。知识库召回的文本切片会追加进模型输入 Token，间接抬高模型费用——这是 RAG 场景最容易被低估的成本项。智能模式下 `AUTO` 按统一刊例价计费，与实际路由到的模型无关。
- **工作流**：按执行路径上实际执行的计费节点求和。内置大模型文档解析暂不计费，但显式调用 ParseX 仍按页/按秒独立出账，不要按"解析免费"估算整体成本。
- **Security**：防御席位费 + 超额 Credits，是少数在按量体系中也使用 Credits 概念的组件。

## 关键参数速查

### 影响 Token 消耗的思考控制参数

| 参数 | 说明 |
| --- | --- |
| `enable_thinking` | 开启/关闭思考模式（混合思考模型） |
| `reasoning_effort` | 推理力度，qwen4-max 映射：`minimal`/`low`→low，`medium`/`high`→high，`xhigh`/`max`→xhigh，`none` 关闭 |
| `thinking_budget` | 思考长度上限，1–262144 |

思考链会计入输出 Token，直接推高费用。约束：qwen4-max 不能同时设置 `reasoning_effort` 和 `thinking_budget`；`auto` 模型不支持 `thinking_budget`（OpenAI 兼容）与 `thinking.budget_tokens`（Anthropic 兼容），需先固定到具体模型。

### 账单查询 API 维度

`GetBillingOverview` / `GetBillingTrend`（版本 `2026-02-10`）中与计费口径相关的维度：

| 维度 Code | 取值示例 |
| --- | --- |
| `MAAS_TYPE` | `inference`、`training`、`model_units`、`capacity_reserved` |
| `FEE_TYPE` | `billing

## 关联主题页

- [test 1](../guides/test-1.md)
- [agent billing](../guides/agent-billing.md)
- [token plan guide](../guides/token-plan-guide.md)
- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [billing api](../api/billing-api.md)
- [model monitoring](../guides/model-monitoring.md)
- [coding plan guide](../guides/coding-plan-guide.md)


