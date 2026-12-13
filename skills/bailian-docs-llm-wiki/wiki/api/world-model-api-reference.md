# world model api reference

世界模型（World Model）API 参考是百炼平台世界模型能力的文档入口，当前收录的是 **HappyOyster** 系列的 Open API。根据 [世界模型](../../raw/model-api-reference/world-model-api-reference.md)，该系列按交互形态拆分为 Adventure、Directing、Acting 三套独立的 Open API 参考，各自维护自己的接口定义与参数说明。本页作为导航与接入指引，具体的请求/响应结构请以对应子参考文档为准。

## 支持的模型与接口

| 模型系列 | 接口 | 文档状态 | 子参考文档路径（raw 目录下） |
| --- | --- | --- | --- |
| HappyOyster | Adventure Open API | 已公开 | `world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md` |
| HappyOyster | Directing Open API | 已公开 | `world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md` |
| HappyOyster | Acting Open API | **邀测中** | `world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md` |

三套接口在 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 中并列列出，属于同一模型系列下的不同能力入口，而非同一接口的不同版本。选型时应先确定业务需要的交互形态，再进入对应子参考。

> **注意**：Acting Open API 在原始文档中明确标注为「邀测中」，未获得邀测资格的账号可能无法调用或无法在控制台看到对应模型。生产环境请勿依赖该接口，直至其状态变更。

## 关键参数

索引页本身**不定义任何请求参数、响应字段或模型名取值**，因此本页不列出具体参数表，以避免与子文档不一致。接入前请在对应子参考中确认以下项：

- **模型标识**：调用时传入的 model 名称及其可用版本。
- **鉴权方式**：API Key 的携带方式与地域/Endpoint 约定。
- **输入结构**： prompt / 初始场景 / 控制指令等输入字段的类型与必填性。
- **交互与输出**：单次请求返回的内容形态，以及是否为多轮/流式交互。
- **调用模式**：同步调用还是「提交任务 + 轮询结果」的异步模式。
- **配额与计费**：并发上限、超时时间、计费单位。

> **注意**：Adventure、Directing、Acting 三套接口的参数命名与调用模式可能不同，不要将某一套的示例代码直接复用到另一套。以 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 下对应子文档为唯一权威来源。

## 使用方式

1. **确定接口**：根据交互形态在 Adventure / Directing / Acting 中选择一套。
2. **确认权限**：Adventure、Directing 按子文档开通即可；Acting 需先申请邀测资格。
3. **阅读子参考**：从子文档获取 Endpoint、鉴权、请求体与响应体定义。
4. **最小化联调**：先用子文档中的最小示例打通一次调用，再叠加业务参数。
5. **补齐工程约束**：按子文档中的限流、超时、重试建议实现客户端逻辑。

## 限制与注意事项

- **文档层级**：本页对应的原始文档是目录型页面，仅包含指向三套 Open API 的链接，不含可直接复制的调用示例。
- **邀测风险**：Acting Open API 处于邀测阶段，接口签名与参数可能在正式发布前发生变化。
- **信息时效**：模型列表与接口状态会随版本迭代更新，若子文档与本页描述冲突，以子文档为准。
- **不要跨接口推断**：未在子文档中出现的参数、模型名或 Endpoint 不应视为可用。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model-api-reference)


