# world model api reference

世界模型（World Model）API 提供基于 HappyOyster 系列模型的交互式世界生成与操控能力。开发者可通过 Adventure、Directing 和 Acting 三组 Open API，分别实现探索式交互、指令式导演控制和角色行为驱动等不同模式的世界模拟。

## 支持的模型与功能

当前世界模型 API 围绕 **HappyOyster** 模型家族展开，提供以下三组接口：

| API 分组 | 说明 | 状态 |
|---|---|---|
| **Adventure Open API** | 探索式世界交互，适用于开放场景的自由探索与生成 | 可用 |
| **Directing Open API** | 导演式控制，通过指令引导世界演化方向与事件编排 | 可用 |
| **Acting Open API** | 角色行为驱动，以角色动作为核心触发世界响应 | 邀测中 |

各 API 的详细参数定义、请求/响应格式及调用示例，请参阅对应的子文档：

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 为总入口索引页
- Adventure 接口详情见 [世界模型](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md)
- Directing 接口详情见 [世界模型](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md)
- Acting 接口详情见 [世界模型](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md)

## 使用方式

1. **选择交互模式**：根据业务场景选择 Adventure（自由探索）、Directing（指令编排）或 Acting（角色驱动）接口。
2. **查阅对应 API 参考**：每组 API 有独立的参数说明和调用规范，进入上述子文档获取完整的请求结构、鉴权方式和返回字段定义。
3. **集成调用**：按照百炼平台统一的 API 鉴权机制完成认证后，向对应端点发送请求。

## 限制与注意事项

> **注意**：Acting Open API 目前处于**邀测阶段**，尚未对所有用户开放。如需使用，请联系平台申请邀测资格。在正式开放前，该接口的参数和行为可能发生变更，请勿在生产环境中依赖。

- 三组 API 面向不同的交互范式，不可混用参数；请严格按照各自参考文档中的字段定义构造请求。
- 世界模型属于计算密集型任务，调用时需关注超时设置与并发配额限制，具体数值以各子文档说明为准。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md)


