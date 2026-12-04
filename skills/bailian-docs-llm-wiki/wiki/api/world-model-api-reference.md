# world model api reference

世界模型（World Model）是百炼平台提供的一类可交互内容生成能力，当前由 HappyOyster 系列模型承载。该系列按使用场景拆分为 Adventure、Directing、Acting 三套独立的 Open API，各自拥有单独的接口定义与参数说明。本页作为索引，帮助开发者快速定位到对应能力的接口文档。

## 支持的模型与功能

目前世界模型目录下仅收录 **HappyOyster** 一个模型系列，其下包含三个子能力：

| 子能力 | 接口文档 | 状态 |
| --- | --- | --- |
| Adventure | [Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) | 已开放 |
| Directing | [Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md) | 已开放 |
| Acting | [Acting Open API参考（邀测中）](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md) | 邀测中，需申请权限 |

> **注意**：原始目录页 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 仅列出上述三个子能力的入口，未给出各能力的功能描述、模型 ID 或版本信息。选型前请以各子 API 参考页中的实际说明为准，不要依据名称推断能力边界。

## 关键参数

世界模型的请求参数**不在本层统一定义**，而是分散在三个子 API 中。Adventure、Directing、Acting 属于不同的调用范式，其请求体结构、必填字段与返回格式互不通用。

因此，集成时请直接查阅目标能力的接口文档获取以下信息：

- 模型标识（model / 模型名称）与可用版本
- 请求端点、HTTP 方法与鉴权方式
- 输入字段（提示词、控制指令、素材引用等）及其取值约束
- 响应结构、任务状态字段与错误码

> **注意**：不要将某一子 API 的参数直接复用到另一子 API。三者虽同属 HappyOyster 系列，但接口契约独立，跨能力复制请求体通常会导致参数校验失败。

## 使用方式

推荐的接入顺序：

1. **确定能力类型**：根据业务场景在 Adventure / Directing / Acting 中选择其一。
2. **阅读对应接口文档**：从上表链接进入具体的 Open API 参考页，确认端点、鉴权与参数定义。
3. **准备凭证与权限**：按百炼平台通用方式配置 API Key；若目标能力处于邀测阶段，需先完成权限开通。
4. **联调与验证**：以文档中的示例请求为基线发起首次调用，再逐步替换为业务输入。

关于 Acting 能力，原文明确标注为「邀测中」，意味着默认账号无法直接调用。请在开发排期前确认白名单状态，避免将其纳入生产链路的强依赖。

## 限制与注意事项

- **能力覆盖有限**：当前世界模型仅有 HappyOyster 一个系列，不存在其他可选模型；如需替代方案，需在平台其他模型分类中查找。
- **邀测能力的可用性风险**：Acting 处于邀测阶段，接口签名、配额与可用性可能在正式发布前发生变更，不建议用于稳定性要求高的线上场景。
- **文档层级较深**：本页及原始目录页均为导航性质，不含可直接执行的调用示例。所有可执行细节位于第三层的子 API 文档中。
- **信息时效性**：模型列表与开放状态会随平台迭代调整，若发现子文档中的模型 ID 或状态标注与本页不一致，以子 API 参考页为准。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model-api-reference)


