# toolkits and frameworks

百炼平台提供多种工具包与框架的集成方案，帮助开发者通过熟悉的接口和生态快速接入平台模型能力。核心支持包括 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)（覆盖 Chat、Responses、Vision、File、Batch、Embedding、Conversations 等场景）以及 LangChain 框架集成。开发者可根据业务需求选择对应的兼容协议或框架进行对接。

## 支持的接口与框架

根据 [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md) 文档，平台当前支持以下集成方式：

### [OpenAI 兼容接口](../concepts/openai-compatible-api.md)系列

| 接口类型 | 说明 |
|---------|------|
| **Chat** | 兼容 OpenAI Chat Completions API，支持文本对话生成 |
| **Responses** | 兼容 OpenAI Responses API |
| **Vision** | 兼容 OpenAI Vision 接口，支持 Qwen-VL 等多模态视觉模型 |
| **File** | 兼容 OpenAI File 接口，用于文件上传与管理 |
| **Batch（文件输入）** | 兼容 OpenAI Batch 接口，支持基于文件的批量推理任务 |
| **Batch Chat** | 兼容 OpenAI Batch Chat 接口，支持批量对话请求 |
| **Embedding** | 兼容 OpenAI Embedding 接口，用于文本向量化 |
| **Conversations** | 兼容 OpenAI Conversations 接口，支持会话管理 |

### 框架集成

- **LangChain**：支持在 LangChain 框架中直接使用百炼平台的模型服务。

## 使用方式

1. **[OpenAI 兼容接口](../concepts/openai-compatible-api.md)**：已有 OpenAI SDK 的项目可通过修改 `base_url` 和 `api_key` 快速迁移至百炼平台，无需大幅改动业务代码。各接口的具体参数和调用方式请参考 [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md) 中对应子文档。

2. **LangChain 集成**：通过配置百炼提供的模型端点，在 LangChain 的 Chain / Agent 工作流中调用平台模型。详细接入步骤参见原始文档中的 LangChain 章节。

## 关键参数

使用 OpenAI 兼容接口时，通常需要关注以下参数：

- `base_url`：需指向百炼平台的兼容端点地址（非 OpenAI 官方地址）。
- `api_key`：使用百炼平台分配的 API Key。
- `model`：填写百炼平台支持的模型名称（如 `qwen-plus`、`qwen-vl-max` 等），而非 OpenAI 原始模型名。

> **注意**：各兼容接口对参数的支持范围可能与 OpenAI 原生接口存在差异，部分高级参数（如 `logprobs`、`tools` 的具体行为等）请以各子文档的实际说明为准。

## 限制和注意事项

- **兼容性边界**：OpenAI 兼容接口并非完全等价于 OpenAI 原生 API，部分功能或参数可能不支持或行为不同，开发时需逐一确认。
- **Batch 接口区分**：平台提供了两种 Batch 模式——"文件输入"和"Batch Chat"，适用场景不同，请根据 [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md) 中的说明选择合适的接口。
- **模型可用性**：不同兼容接口支持的模型列表可能不同，例如 Vision 接口仅适用于多模态模型，Embedding 接口仅适用于向量化模型。
- **版本演进**：接口能力和支持范围会随平台更新而变化，建议定期查阅最新文档以获取准确信息。

## 来源文档

- [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md)


