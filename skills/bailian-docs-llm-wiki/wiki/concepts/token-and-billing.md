# Token 计量与计费

Token 是百炼平台衡量模型输入与输出文本量的基本单位，也是绝大多数模型调用、训练费用的计量基础。平台以「输入 Token / 输出 Token 分别计价」为核心口径，叠加缓存折扣、阶梯单价、思考模式合并计费等规则，最终形成按量后付费账单；订阅制产品（Token Plan、Coding Plan）则在此基础上换算为 Credits 或请求次数额度。

## 一、计量口径：哪些 Token 会被计入

| 计量项 | 含义 | 计费影响 |
| --- | --- | --- |
| `input_tokens` | 请求侧全部输入 Token（含 Prompt、历史消息、检索切片等） | 按输入单价结算，同时决定阶梯档位 |
| `output_tokens` | 模型生成内容 Token | 按输出单价结算 |
| `cache_read_tokens` | 命中上下文缓存的输入 Token | 显式缓存命中按标准输入价 **10%** |
| `cache_creation_tokens` | 创建显式缓存写入的输入 Token | 按标准输入价 **125%** |
| 思维链 Token | 思考模式下模型的推理过程输出 | 与回答**合并**按输出单价计费 |
| 训练 Token | 训练数据 + 混合训练数据 Token 总量 | 乘以循环次数与训练单价 |

> **关键约束**：`cache_read_tokens` 与 `cache_creation_tokens` **已包含在 `input_tokens` 中**。计算 `total_tokens` 时不要重复叠加，否则用量核对会翻倍。

不同模型类型的计量单位并不统一：文本生成/视觉理解/向量模型按 Token，图像生成按张，视频生成按秒，语音模型按秒、字符或 Token（视模型而定）。做成本估算前先确认目标模型的计量单位。

## 二、各场景中的使用方式

### 1. 实时推理（默认按量后付费）

- **阶梯计费**：单价由**单次请求的输入 Token 总量**决定，落在哪一档，该请求的全部 Token 就按该档单价结算。区间记法中 K = 1,000、M = 1,000,000（128K = 128,000 Token）。这意味着长上下文请求可能整体跳档，而非只对超出部分加价。
- **地域与服务部署范围差异**：同一模型在华北2（北京）、弗吉尼亚本地部署、新加坡国际部署下单价不同。例如 qwen4-max 北京为 10 / 30 元每百万 Token（输入/输出），海外部署为 10.938 / 32.813。
- **快照版本影响计费**：带日期后缀的版本与不带日期的别名是两个独立计费实体，免费额度也不互通。切换 `model` 参数时需确认快照版本。

### 2. Batch 调用与上下文缓存

- Batch 调用按实时推理单价的 **50%** 结算，仅部分模型支持。
- 上下文缓存分显式与隐式两种：显式缓存创建 125%、命中 10%；Flow Agent 的智能体应用启用**隐式缓存**（自动生效、不可关闭），暂不支持配置显式缓存。
- **Batch 折扣与缓存折扣不可同时生效**，设计降本方案时需二选一。

### 3. 模型训练与部署

```
训练费用 = (训练数据 Token 总数 + 混合训练数据 Token 总数) × 循环次数 × 训练单价
```

最小计费单位为 1 Token。训练完成后需先部署才能调用，部署侧按 Token / 算力单元 / 模型单元 / 预置吞吐单元等不同形态计费，对应不同商品 Code。吞吐预留为预付费（按天、按 8h）或后付费（按小时），**预留容量内的调用不再额外收取 Token 费**。

### 4. Agent 与 RAG 场景

Agent 的费用是「运行时 + 模型 Token + 组件」的叠加，Token 只是其中一层：

- **Managed Agents**：会话运行时 0.5 元/小时 + 模型 Token 费 + 工具/MCP 调用费 + 沙箱持久化，四项独立计费。
- **Flow Agent**：编排本身不收费，工作流按执行路径上各计费节点的调用量求和，未进入执行路径的节点不产生 Token 消耗。智能模式下 AUTO 按统一刊例价计费，与实际路由到的模型无关。
- **RAG 知识库**：规格费用（运行时长）+ 模型 Token 费。两个放大系数需要特别注意——挂载 N 个知识库时 Query 向量化与 Rerank 的 Token 消耗按 **N 倍**增加；Rerank 费用取决于**初步召回总切片数**（向量 TopK + 关键词 TopK，默认各 50），而非最终返回数量。降本手段是关闭重排或下调 TopK（取值 10–100）。

### 5. 全妙轻应用

多数轻应用直接透传底层模型的输入/输出 Token 单价（如千问-Plus 0.0008 / 0.002 元每千 Token），但存在显著例外：影视互娱剧本创作的全妙-Max 输入输出均为 0.06 元/千 Token。视频类应用采用「大模型推理 Token + 多模态处理 + 可选增值项」的复合结构，且**新人免费额度不适用于**视频理解与智能拆条。

### 6. 订阅制：Credits 与请求次数

| 体系 | 计量单位 | 与 Token 的关系 |
| --- | --- | --- |
| 按量计费 | Token | 直接按输入/输出单价结算 |
| Token Plan | Credits | 由输入 Token、缓存 Token、输出 Token 按模型单价共同折算 |
| Coding Plan | 请求次数 | 不按 Token 计量，按实际模型调用次数扣额度 |

Credits ≠ Token。团队版 `qwen3.6-plus` 示例：输入 8,349 Token → 1.67 Credits，缓存 40,794 Token → 0.82 Credits，输出 573 Token → 0.69 Credits，合计约 3.18 Credits。可见缓存 Token 虽多但折算单价极低。

Coding Plan Pro 则以次数封顶：每 5 小时 6,000 次（滚动恢复）、每周 45,000 次、每月 90,000 次。一次提问按实际模型调用次数扣减，简单任务约 5–10 次，复杂任务 10–30+ 次。

> **凭证隔离**：三套体系的 Key 与 Base URL 不互通。Token Plan 用 `sk-sp-` + Token Plan Base URL；Coding Plan 用 `sk-sp-` + `coding.dashscope.aliyuncs.com`；按量计费用 `sk-` + `dashscope.aliyuncs.com`。误用会产生按量费用，且**无法事后用 Credits 抵扣或退款**。

## 三、关键参数与配置

### 影响 Token 消耗的推理参数

| 参数 | 说明 | 计费影响 |
| --- | --- | --- |
| `enable_thinking` | 开启/关闭思考 | 开启后思维链计入输出 Token |
| `thinking_budget` | 限制思考长度，1–262144 | 直接封顶思维链输出成本 |
| `reasoning_effort` | 推理力度档位 | 间接影响输出 Token 量 |

约束：qwen4-max 不能同时设置 `reasoning_effort` 和 `thinking_budget`；`auto` 模型不支持 `thinking_budget`（OpenAI 兼容）与 `thinking.budget_tokens`（Anthropic 兼容），需固定到具体模型后再设置。

### 免费额度与用完即停

- 首次开通自动发放，需实名认证；**仅华北2（北京）**地域模型享有，有效期 90 天，过期作废不补发。
- 每个模型独立额度（通常 100 万 Token），**输入与输出共用同一总额度**；主账号与 RAM 子账号共享。
- 仅抵扣**实时推理**，Batch、调优、部署、自定义模型均不可抵扣。
- 「免费额度用完即停」默认关闭，开启后额度耗尽返回 HTTP 403、错误码 `AllocationQuota.FreeTierOnly`，不再扣费。开关变更有生效延迟，关闭后约需半小时恢复按量付费。

### 抵扣顺序

- 按量体系：**免费额度 > 资源包 > 按量付费**（RAG 规格费用同理）。节省计划只抵扣模型调用费，不抵扣规格费用。
- Token Plan：**当前订阅月套餐额度 > 用量包**（团队版从共享用量包抵扣，多包时优先最近到期）。全部用尽返回 `429 insufficient_quota`，**不会自动转为按量计费**。

## 四、用量查询与成本核对

### Usage API（Managed Agents）

`POST /usage/summary` 与 `POST /usage/trend`，支持 workspace / agent / session 维度（session 仅

## 关联主题页

- [test 1](../guides/test-1.md)
- [agent billing](../guides/agent-billing.md)
- [managed agents api usage api](../api/managed-agents-api-usage-api.md)
- [billing api](../api/billing-api.md)
- [token plan guide](../guides/token-plan-guide.md)
- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [model monitoring](../guides/model-monitoring.md)
- [agent development light application billing document](../guides/agent-development-light-application-billing-document.md)


