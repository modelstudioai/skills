# world model api reference

百炼平台的世界模型（World Model）API 提供基于 HappyOyster 系列模型的交互式世界生成与操控能力。开发者可通过 Adventure、Directing、Acting 三组 Open API 实现不同粒度的世界模拟与控制。本文汇总各 API 的入口与核心信息，便于快速定位所需接口文档。

## 支持的模型与功能

当前世界模型 API 围绕 **HappyOyster** 模型族展开，提供以下三组接口：

| API | 说明 | 状态 |
|-----|------|------|
| Adventure Open API | 探索式世界交互接口 | 正式可用 |
| Directing Open API | 导演式世界控制接口 | 正式可用 |
| Acting Open API | 表演式角色驱动接口 | **邀测中** |

详细接口定义与参数说明请参阅 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 原始文档中的子页面链接。

## 关键参数与使用方式

各 API 的具体请求参数、响应结构及调用示例分布在独立的参考文档中：

- **Adventure Open API**：适用于开放式场景探索，具体参数见其专属参考页。
- **Directing Open API**：适用于对世界状态进行精确指令控制，具体参数见其专属参考页。
- **Acting Open API**：适用于角色行为驱动的交互场景，目前处于邀测阶段，需申请开通后方可调用。

> **注意**：Acting Open API 当前为邀测状态，未获得邀测资格的账号调用将返回权限错误。请以 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 页面标注的最新状态为准。

## 限制和注意事项

1. **模型范围**：当前仅支持 HappyOyster 系列，暂无其他世界模型接入。
2. **邀测限制**：Acting Open API 尚未全量开放，生产环境集成前请确认账号已获授权。
3. **文档时效性**：各子 API 的参数与能力可能随版本迭代更新，建议定期核对 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 原始文档以获取最新变更。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model-api-reference)


