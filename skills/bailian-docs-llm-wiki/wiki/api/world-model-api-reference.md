# world model api reference

百炼平台的世界模型 API 主要集成了 HappyOyster 系列能力，旨在为开发者提供沉浸式的交互体验接口。该模块目前涵盖冒险、导演及表演三大核心场景，支持通过 Open API 进行调用与集成。开发者可根据具体业务需求选择相应的子模块文档进行深入对接。

### 支持的模型与功能

HappyOyster 世界模型提供了三种主要的交互模式，分别对应不同的应用场景：

1.  **Adventure（冒险）**：侧重于探索与互动叙事，适用于游戏化或沉浸式故事体验场景。详细接口定义请参考 [Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md)。
2.  **Directing（导演）**：允许用户以“导演”视角控制场景元素与镜头语言，适用于视频生成或交互式内容创作。具体参数说明见 [Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md)。
3.  **Acting（表演）**：聚焦于角色动作与表情驱动，目前处于邀测阶段。相关接入指南请查阅 [Acting Open API参考（邀测中）](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md)。

### 关键参数与使用方式

由于各子模块的功能侧重点不同，具体的请求参数（如 Prompt 结构、控制指令、输出格式等）需参照各自独立的 API 文档。建议开发者在集成前，首先明确业务场景属于上述哪一类模式，并严格遵循对应文档中的鉴权机制与数据格式规范。

> **注意**：`Acting` 模块当前标注为“邀测中”，这意味着其接口稳定性、可用性及配额限制可能与其他正式发布的模块存在差异。在生产环境使用前，请务必确认是否已获得测试权限，并关注后续版本更新日志。

### 限制和注意事项

*   **访问权限**：部分高级功能或特定模型可能需要申请白名单或具备特定的账号等级才能调用。
*   **文档时效性**：世界模型技术迭代较快，API 字段可能会随版本更新发生变动。请以最新发布的 [Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) 等官方文档为准，避免依赖过时的缓存信息。
*   **错误处理**：建议在代码中实现完善的重试机制与错误码解析逻辑，特别是针对网络波动或服务端限流的情况。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model-api-reference)


