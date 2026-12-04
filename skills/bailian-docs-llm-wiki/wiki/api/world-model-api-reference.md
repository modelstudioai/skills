# world model api reference

世界模型（World Model）API 提供基于 HappyOyster 系列模型的交互式世界生成与操控能力。开发者可通过 Adventure、Directing、Acting 三组 Open API 实现不同模式的世界模拟交互，适用于游戏场景生成、虚拟环境构建等应用。当前 Acting API 处于邀测阶段，需申请开通后方可使用。

## 支持的模型与功能

HappyOyster 是当前百炼平台提供的世界模型系列，包含以下三组 API：

| API | 说明 | 状态 |
|-----|------|------|
| **Adventure Open API** | 探索模式，支持在生成的世界中进行自由探索与交互 | 已开放 |
| **Directing Open API** | 导演模式，支持对世界场景进行编排与控制 | 已开放 |
| **Acting Open API** | 表演模式，支持角色在世界中的行为驱动 | 邀测中 |

各 API 的详细接口定义与参数说明参见 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 下的子文档。

## 关键参数与使用方式

每组 API 的具体请求参数、响应结构及调用流程各不相同，开发者应根据业务场景选择对应模式：

- **Adventure**：适用于需要用户自主探索的场景，参考 [Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md)。
- **Directing**：适用于需要程序化控制场景演变的场景，参考 [Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md)。
- **Acting**：适用于角色行为驱动的交互场景，参考 [Acting Open API参考（邀测中）](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md)。

调用前需完成百炼平台的 API Key 申请与鉴权配置，具体接入方式遵循平台统一的 OpenAPI 规范。

## 限制与注意事项

> **注意**：Acting Open API 当前处于邀测阶段，未获得邀测资格的账号无法调用该接口。如需使用，请联系百炼平台申请开通。

- 三组 API 面向不同的交互范式，不可混用参数或端点。
- 世界模型的推理计算量较大，建议关注各接口的超时设置与并发限制（详见各子文档）。
- 模型能力与接口规格可能随版本迭代更新，请以 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 页面及各子文档的最新内容为准。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md)


