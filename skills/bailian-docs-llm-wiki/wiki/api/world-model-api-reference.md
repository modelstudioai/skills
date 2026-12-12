# world model api reference

世界模型（World Model）是百炼平台提供的一类可交互生成式模型 API，当前对外开放的模型系列为 **HappyOyster**。本页作为世界模型 API 的入口索引，说明可用的接口分支、如何定位对应的参数文档，以及接入前需要注意的事项。具体的请求参数、响应结构和示例代码以各子接口参考文档为准。

## 支持的模型与接口

根据 [世界模型](../../raw/model-api-reference/world-model-api-reference.md)，HappyOyster 系列目前提供三个独立的 Open API 分支：

| 接口分支 | 状态 | 参考文档路径 |
| --- | --- | --- |
| Adventure Open API | 已开放 | `world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md` |
| Directing Open API | 已开放 | `world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md` |
| Acting Open API | **邀测中** | `world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md` |

三个分支面向不同的交互控制方式，属于并列的能力入口而非同一接口的不同版本。选择哪一个分支，取决于你的应用是「自由探索式交互」「按指令编排场景」还是「角色行为驱动」，具体语义与适用场景请查阅对应子文档。

> **注意**：Acting Open API 在 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 中明确标注为「邀测中」，未获得邀测资格的账号调用会失败。生产环境请勿依赖该分支，或先通过工单/商务渠道申请开通。

## 关键参数

世界模型的入口文档本身不包含参数定义，参数按接口分支拆分维护。接入时请按以下顺序查阅：

1. **模型标识（model）**：确定要调用的 HappyOyster 具体模型名及版本，取值范围见各分支参考文档。
2. **输入内容**：初始场景/图像/文本提示等输入字段的类型与约束。
3. **交互控制字段**：Adventure、Directing、Acting 三个分支的差异主要体现在这一层，是选型的核心依据。
4. **会话与状态管理**：世界模型为有状态的连续交互，需关注会话标识、状态延续与超时相关字段。
5. **输出规格**：分辨率、时长、帧率、返回形式（同步结果或异步任务 ID）等。

> **注意**：上述条目为参数分类导航，**不是**字段清单。字段名、必填性、默认值和取值上限必须以 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 所指向的具体 Open API 参考文档为准，不要跨分支复用参数结构。

## 使用方式

1. **开通与鉴权**：在百炼控制台开通世界模型相关服务，创建 API Key，并按百炼通用方式在请求头中携带鉴权信息。
2. **选择分支**：根据交互形态在 Adventure / Directing / Acting 中选择一个分支，阅读其 Open API 参考文档。
3. **建立会话**：按子文档定义创建世界会话或提交生成任务，获取会话/任务标识。
4. **持续交互**：在会话生命周期内提交控制指令并拉取生成结果；若为异步任务模式，需实现轮询或回调处理。
5. **结束与清理**：交互结束后按文档要求释放会话，避免持续计费或状态残留。

建议先在测试环境用最小输入跑通「创建 → 交互 → 结束」完整链路，再接入业务逻辑。

## 限制与注意事项

- **邀测限制**：Acting 分支需申请资格，未开通账号不可用。
- **有状态调用**：世界模型交互依赖会话上下文，不能按无状态的单次文本生成方式简单重试；重试逻辑需考虑会话是否已失效。
- **分支不通用**：三个 Open API 的参数与返回结构相互独立，切换分支等同于重新对接，不要假设兼容。
- **文档时效性**：入口页仅列出目录结构，模型名称、可用区域、计费与配额信息可能随版本更新变化。

> **注意**：本页内容基于入口索引文档整理，未包含具体的限流阈值、计费单价与地域可用性数据。上线前请以 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 链接的最新子文档及控制台实际展示为准。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model-api-reference)


