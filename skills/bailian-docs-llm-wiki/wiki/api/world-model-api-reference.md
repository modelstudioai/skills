# world model api reference

世界模型（World Model）是百炼平台提供的一类可交互内容生成能力，当前由 HappyOyster 系列对外提供 Open API。该系列按交互方式划分为 Adventure、Directing、Acting 三套接口，分别面向不同的使用场景与调用模式。本页汇总入口信息，具体请求参数与返回结构请查阅各子接口文档。

## 支持的模型与功能

目前世界模型目录下仅收录 **HappyOyster** 一个模型系列，包含以下三套 Open API：

| 接口 | 说明 | 可用状态 |
| --- | --- | --- |
| Adventure Open API | HappyOyster 冒险类交互接口 | 已开放 |
| Directing Open API | HappyOyster 导演/指令控制类接口 | 已开放 |
| Acting Open API | HappyOyster 表演/动作类接口 | **邀测中** |

完整的接口清单与层级关系见 [世界模型](../../raw/model-api-reference/world-model-api-reference.md)。

## 关键参数

原始索引页仅列出接口目录，未给出统一的请求参数定义。Adventure、Directing、Acting 三套接口的入参、鉴权方式、任务提交与结果查询字段各自独立，需分别参考对应的子文档：

- Adventure：`world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md`
- Directing：`world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md`
- Acting：`world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md`

> **注意**：不要假设三套接口共享同一套参数命名或调用流程。在集成前请以各自子文档中的字段定义为准，避免跨接口复用请求体。

## 使用方式

1. 根据业务场景选择接口：需要探索式交互选 Adventure，需要按指令控制生成过程选 Directing，需要角色动作驱动选 Acting。
2. 打开对应子接口文档，确认 endpoint、鉴权 header 与请求体结构。
3. 按子文档描述的流程发起调用并获取结果。

接口目录入口统一维护在 [世界模型](../../raw/model-api-reference/world-model-api-reference.md)，新增模型或接口时会在此页更新。

## 限制和注意事项

- **Acting Open API 处于邀测阶段**，未获得邀测资格的账号无法调用，需先申请开通。该状态在 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 中以「邀测中」标注。
- 本页为索引性文档，不包含限流、计费、超时等具体约束；这些信息以各子接口文档为准。
- 世界模型属于较新的能力分类，接口可能随版本迭代调整，建议在代码中对返回字段做兼容性处理，并定期回查原始文档。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model-api-reference)



