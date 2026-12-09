# world model api reference

百炼平台的世界模型（World Model）API 提供对 HappyOyster 系列模型的程序化访问能力，支持冒险生成、导演控制和表演交互等场景。开发者可通过 Open API 集成世界模型能力，构建沉浸式内容生成应用。当前部分接口处于邀测阶段，需申请开通后方可使用。

## 支持的模型与功能

世界模型目前以 **HappyOyster** 为核心模型系列，提供以下三组 Open API：

| API | 说明 | 状态 |
|-----|------|------|
| Adventure Open API | 冒险场景生成与交互 | 已开放 |
| Directing Open API | 导演模式控制，用于编排和调度世界模型行为 | 已开放 |
| Acting Open API | 表演/角色扮演交互 | **邀测中** |

各 API 的详细接口定义、请求参数及响应结构，请参阅 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 中列出的子文档。

## 关键参数与使用方式

由于原始索引页仅列出 API 目录，具体参数需参考各子 API 文档：

- **Adventure Open API**：适用于需要动态生成冒险叙事或场景的应用，调用方式及参数详见对应参考文档。
- **Directing Open API**：面向需要对世界模型输出进行精细控制的场景，如镜头调度、情节编排等。
- **Acting Open API**：面向角色驱动的表演交互场景，当前处于邀测阶段。

> **注意**：Acting Open API 标注为"邀测中"，未获得邀测资格的账号调用该接口可能返回权限错误。请在百炼控制台确认开通状态后再集成。

建议开发者按照以下步骤接入：

1. 在百炼平台开通世界模型服务并获取 API Key。
2. 根据业务场景选择对应的 API（Adventure / Directing / Acting）。
3. 参照 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 下各子文档完成接口对接。
4. 如需使用 Acting Open API，提前提交邀测申请。

## 限制与注意事项

- **邀测限制**：Acting Open API 尚未全量开放，生产环境集成前务必确认接口可用性。
- **文档完整性**：当前索引页仅提供 API 目录入口，完整的请求/响应 Schema、错误码、速率限制等信息需查阅各子 API 参考文档。
- **模型迭代**：世界模型属于较新的能力方向，API 接口可能存在版本变更，建议关注 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 页面的更新公告。
- **计费与配额**：具体的调用计费和 QPS 限制请以百炼控制台实际配置为准，索引文档中未包含相关信息。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model-api-reference)


