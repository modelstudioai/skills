# world model api reference

世界模型（World Model）是百炼平台提供的一类可交互内容生成能力，当前由 HappyOyster 系列模型承载。该 API 参考页本身是一个索引入口，按使用场景拆分为 Adventure、Directing、Acting 三套 Open API，各套接口的请求参数与返回结构需查阅对应的子文档。本文汇总入口结构、接入路径与选型建议，便于开发者快速定位所需接口。

## 支持的模型与功能

目前世界模型目录下仅列出 **HappyOyster** 一个模型系列，其下划分为三个独立的 Open API：

| API | 状态 | 参考文档 |
| --- | --- | --- |
| Adventure Open API | 已开放 | [Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) |
| Directing Open API | 已开放 | [Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md) |
| Acting Open API | 邀测中 | [Acting Open API参考（邀测中）](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md) |

三套 API 面向不同的交互控制方式，属于并列关系而非版本迭代关系。选型时应先确定业务需要的控制粒度，再进入对应子文档，不要假设三者共用同一套请求体。

> **注意**：Acting Open API 处于邀测阶段，未获得白名单的账号调用可能直接返回权限类错误。上线前请先确认开通状态，避免将其作为默认链路。

## 关键参数

原始索引页 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 只提供了目录层级，未列出任何字段定义。因此：

- **模型标识（model）**、输入输出结构、鉴权方式、异步任务轮询规则等，均以各子文档为准。
- 不同 API 的参数命名可能存在差异，跨 API 复用代码时需逐字段核对，不要直接套用其他模态（如文本、图像生成）的参数模板。
- 若子文档中出现与本页目录不一致的接口名称或状态描述，以子文档的最新版本为准，并同步反馈给文档维护方。

## 使用方式

1. **确定场景**：根据交互需求在 Adventure / Directing / Acting 中选择一套 API。
2. **查阅子文档**：进入上表对应的参考页，获取完整的 endpoint、请求参数、响应示例与错误码。
3. **准备凭证**：使用百炼平台的 API Key 完成鉴权，具体 Header 形式见子文档说明。
4. **联调验证**：先用最小请求体跑通单次调用，再接入业务侧的重试、超时与任务状态管理逻辑。
5. **灰度上线**：对邀测中的接口保留降级开关，便于权限或配额变动时快速切换。

## 限制与注意事项

- **文档覆盖范围有限**：本页为索引性质，不包含限流阈值、计费单价、并发上限等信息，这些内容需在子文档或产品计费页中确认。
- **邀测能力不稳定**：Acting Open API 的接口签名与可用性在邀测期内可能调整，建议锁定版本并关注变更通知。
- **模型列表会扩展**：当前仅 HappyOyster 一个系列，后续新增模型会追加到同一目录下，集成时避免把模型名硬编码在多处。
- **不要跨 API 推断行为**：三套 API 的会话生命周期、状态保持方式可能不同，需分别验证。

完整的目录结构与最新子页面链接，请以 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 原始页面为准。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model-api-reference)



