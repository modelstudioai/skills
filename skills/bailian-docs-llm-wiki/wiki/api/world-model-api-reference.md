# world model api reference

世界模型（World Model）是百炼平台提供的一类可交互世界生成/推演模型能力，当前对外暴露的模型系列为 **HappyOyster**。本文基于 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 索引页整理，说明该目录下包含哪些 Open API、各自的可用状态，以及开发者应如何进入对应的接口参考文档。具体的请求参数、响应结构与示例代码均定义在各子 API 参考中，本页不重复展开。

## 支持的模型与接口

根据 [世界模型](../../raw/model-api-reference/world-model-api-reference.md)，HappyOyster 系列下提供三套 Open API：

| 接口 | 文档入口（相对原文目录） | 可用状态 |
| --- | --- | --- |
| Adventure Open API | `world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md` | 已列出，正式参考 |
| Directing Open API | `world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md` | 已列出，正式参考 |
| Acting Open API | `world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md` | **邀测中**，需获得邀测资格 |

三套接口按交互模式拆分（探索 / 导演 / 表演），面向不同的控制粒度与使用场景。选型时请以各自子文档中的能力描述为准，索引页本身不描述功能差异。

## 关键参数

> **注意**：[世界模型](../../raw/model-api-reference/world-model-api-reference.md) 为目录型页面，**未包含任何请求参数、响应字段、错误码或计费/限流说明**。请勿依据本页推断参数名或默认值。

集成时需要从对应子 API 参考中确认以下要素：

- 接口地址与调用协议（同步 / 异步任务式）。
- 鉴权方式与所需的 API Key 权限范围。
- 模型标识（`model` 取值）及是否需指定 HappyOyster 下的具体版本。
- 输入内容格式（文本 / 图像 / 控制指令等）与取值约束。
- 任务查询、结果获取方式及超时/重试策略（若为异步接口）。

## 使用方式

1. **确定交互模式**：先根据业务需要的控制方式，在 Adventure / Directing / Acting 中选定一套接口。
2. **确认可用性**：若选择 Acting Open API，需先确认账号已获得邀测资格，否则调用会因权限不足失败。
3. **阅读子参考**：进入 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 中对应的子文档链接，按其中的请求示例完成鉴权与首次调用。
4. **联调与验证**：以子文档给出的响应结构为准做解析，避免跨接口复用同一套解析逻辑（三套接口的输入输出并不保证一致）。

## 限制与注意事项

- **Acting 处于邀测阶段**：接口路径、参数与可用性可能在正式发布前变更，不建议直接用于生产链路。
- **不要跨接口套用参数**：Adventure、Directing、Acting 是独立参考文档，参数集合与语义各自定义。
- **本页信息粒度有限**：模型上下文/时长上限、并发与 QPS 限制、计费口径等均未在索引页给出，需在子文档或产品计费页确认。
- **文档时效性**：目录结构可能随模型迭代新增或下线接口，集成前建议重新核对 [世界模型](../../raw/model-api-reference/world-model-api-reference.md) 的最新列表。

## 来源文档

- [世界模型](../../raw/model-api-reference/world-model-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/world-model-api-reference)


