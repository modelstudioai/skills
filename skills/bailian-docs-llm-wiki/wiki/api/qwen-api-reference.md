# qwen api reference

百炼平台为文本生成模型（Qwen 系列）提供四套调用接口：OpenAI 兼容 Chat Completions、OpenAI 兼容 Responses、Anthropic 兼容 Messages，以及原生 DashScope 接口。四者面向同一批模型，差异主要体现在协议兼容性、内置工具能力和参数覆盖范围上。本文说明各接口的定位与选型建议，具体请求/响应字段请查阅 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) 中链接的各接口子文档。

## 接口一览与能力对比

| 接口 | 协议兼容性 | 主要特点 | 适用场景 |
| --- | --- | --- | --- |
| OpenAI 兼容 Chat Completions | 与 OpenAI 客户端库直接兼容 | 迁移成本最低，生态工具可直接接入 | 已有 OpenAI 应用迁移、接入第三方框架/工具 |
| OpenAI 兼容 Responses | OpenAI Responses 协议 | 内置联网搜索、代码解释器、网页内容提取；自动管理对话历史 | 需要内置工具链、不想手动维护多轮上下文 |
| Anthropic 兼容 Messages | 兼容 Anthropic Messages API | 支持思考（thinking）与工具调用 | 已有 Anthropic SDK 应用迁移 |
| DashScope | 百炼原生协议 | 功能集与参数支持最完整 | 需要用到百炼特有能力或全量参数控制 |

以上接口清单与定位来自 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)。

## 选型建议

- **迁移现有 OpenAI 应用**：优先选 Chat Completions，通常只需替换 `base_url` 与 `api_key`，业务代码改动最小。
- **迁移现有 Anthropic 应用**：选 Messages 接口，保留原有 SDK 调用方式，同时可使用思考与工具调用能力。
- **需要联网搜索 / 代码执行 / 网页提取**：选 Responses，工具由服务端内置并自动编排，无需自行实现工具回路。
- **需要最细粒度的参数控制或百炼独有功能**：选 DashScope 原生接口；兼容层可能不会暴露全部原生参数。

## 关键参数与使用方式

四套接口共享同一套模型资源，调用时的通用要素为：

- **鉴权**：使用百炼 API Key。[OpenAI 兼容接口](../concepts/openai-compatible-api.md)通过 SDK 的 `api_key` 传入，DashScope 通过其原生鉴权方式传入。
- **模型标识**：请求中指定 Qwen 系列模型名称（如商用版/开源版不同规格），可用模型清单以控制台与模型列表文档为准。
- **输入内容**：Chat Completions 与 DashScope 以消息列表（`messages`）组织多轮上下文；Responses 可由服务端托管历史，无需每轮回传完整上下文。
- **流式输出**：按需开启流式返回，逐段消费增量内容。
- **工具调用**：Chat Completions / Messages / DashScope 走标准的 function call 回路（模型返回调用意图 → 客户端执行 → 回传结果）；Responses 的内置工具由服务端执行。

> **注意**：[文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) 为接口索引页，未列出各接口的完整参数表、取值范围与默认值。参数字段名、必填性、模型支持范围请以对应子文档（Chat Completions / Responses / Messages / DashScope）为准，不要跨接口套用参数名。

最小调用流程：

1. 在百炼控制台开通服务并创建 API Key。
2. 根据上表选择接口，安装对应 SDK（OpenAI SDK / Anthropic SDK / DashScope SDK）或直接发起 HTTP 请求。
3. 配置 `base_url` 指向百炼兼容端点，填入 API Key 与模型名称。
4. 发送请求，处理返回内容；多轮场景下按所选接口的约定维护或托管上下文。

## 限制与注意事项

- **兼容 ≠ 等价**：兼容接口只保证协议层可用，OpenAI / Anthropic 的部分参数在百炼侧可能不生效或被忽略；需要完整参数支持时使用 DashScope。
- **上下文管理方式不同**：Chat Completions、Messages、DashScope 需由调用方自行拼接历史消息；Responses 自动管理对话历史。切换接口时注意避免历史重复传入或丢失。
- **内置工具的可用性**：联网搜索、代码解释器、网页内容提取目前明确列在 Responses 接口下，其他接口是否支持及计费方式需查阅子文档确认。
- **思考（thinking）能力**：文档明确 Anthropic 兼容 Messages 支持思考与工具调用；其他接口的思考开关参数名与开启条件不统一，需分别确认。
- **模型与接口的覆盖关系**：并非所有模型都在全部四套接口上可用，上线前应以目标模型在目标接口下的实际调用结果验证。

## 来源文档

- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)


