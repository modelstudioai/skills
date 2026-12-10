# world model api reference

百炼平台的世界模型（World Model）API 提供基于 HappyOyster 系列模型的交互式世界生成与操控能力。开发者可通过 Adventure、Directing 和 Acting 三组 Open API，分别实现探索式交互、指令式导演控制和角色行为驱动等不同模式。本文汇总各 API 的入口与核心概念，帮助开发者快速定位所需接口。

## 支持的模型与功能

当前世界模型 API 围绕 **HappyOyster** 模型族展开，提供以下三组能力：

| API 分组 | 说明 | 状态 |
|---------|------|------|
| **Adventure Open API** | 探索式世界交互，支持开放式场景漫游与发现 | 已开放 |
| **Directing Open API** | 导演式控制，通过指令精确调度世界中的事件与元素 | 已开放 |
| **Acting Open API** | 角色行为驱动，以角色视角执行动作并影响世界状态 | **邀测中** |

> **注意**：Acting Open API 目前处于邀测阶段，尚未对所有用户开放。如需使用，请通过百炼平台申请邀测资格。

详细的接口定义、请求/响应结构及参数说明，请参阅 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 中列出的各子文档。

## 关键参数与使用方式

各 API 分组的具体参数和使用流程有所不同，以下为通用接入指引：

1. **获取 API Key**：在百炼控制台创建并获取 API Key，用于所有世界模型接口的鉴权。
2. **选择 API 分组**：根据业务场景选择合适的 API：
   - 需要自由探索 → Adventure Open API
   - 需要精确编排场景事件 → Directing Open API
   - 需要角色级动作交互 → Acting Open API（需邀测资格）
3. **查阅对应参考文档**：每组 API 均有独立的 OpenAPI 参考页，包含完整的端点列表、请求体结构和返回字段定义。

各分组的详细参数说明请参考原始文档中的子页面链接：[世界模型](../../raw/model-api-reference/world-model-api-reference.md)。

## 限制与注意事项

- **邀测限制**：Acting Open API 仅对获得邀测资格的用户开放，未获资格的调用将返回权限错误。
- **模型范围**：当前世界模型 API 仅支持 HappyOyster 系列，暂不涉及其他模型族。
- **接口独立性**：Adventure、Directing、Acting 三组 API 各自独立，端点和参数体系不互通，请勿混用。
- **文档时效性**：世界模型能力仍在迭代中，建议定期查阅 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 获取最新的接口变更与新增能力。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model-api-reference)


