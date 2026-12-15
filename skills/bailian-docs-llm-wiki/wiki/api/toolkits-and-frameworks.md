# toolkits and frameworks

阿里云百炼平台提供丰富的工具包与框架支持，旨在帮助开发者无缝集成大模型能力。核心包括对 OpenAI 标准接口（Chat、Responses、Vision、File、Batch、Embedding、Conversations）的全面兼容，以及对 LangChain 等主流应用开发框架的原生支持。通过调整 API Key、Base URL 和模型名称，即可将现有代码快速迁移至百炼服务。

## 支持的模型与功能

百炼的兼容接口覆盖了从基础对话到复杂智能体构建的全场景需求：

*   **文本生成与对话**：支持 Qwen 系列（Max/Plus/Flash/Omni）、DeepSeek、Kimi、GLM、MiniMax 等模型。其中 [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) 提供了标准的 `chat.completions` 接口，而 [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) 则作为演进版本，内置了联网搜索、代码解释器等 Agent 原生工具，并简化了上下文管理。
*   **多模态理解**：[OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) 支持 Qwen-VL 和 Qwen-OCR 模型，允许在消息中直接传入图像 URL 或 Base64 编码进行视觉分析。
*   **向量化与检索**：[OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) 支持 `text-embedding-v1` 至 `v4` 及 `qwen3.7-text-embedding` 等模型，用于构建语义检索系统。注意多模态 Embedding 模型不支持此兼容接口。
*   **文件与批量处理**：[OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) 允许上传文档用于长上下文问答（Qwen-Long）或数据提取。[OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) 支持异步批量推理，费用仅为实时调用的 50%；[OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) 则提供同步等待结果的批量对话模式。
*   **会话管理**：[OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) 配合 Responses API，实现跨设备、跨时间的对话状态持久化，无需手动维护消息历史。
*   **框架集成**：[在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) 支持通过 `langchain_openai` 或 `langchain_community` (DashScope) 接入 Python、JavaScript 和 Java 环境。

## 关键参数配置

使用兼容接口时，需重点配置以下三个参数：

1.  **API Key**：必须使用阿里云百炼生成的 API Key。建议将其配置在环境变量 `DASHSCOPE_API_KEY` 中以降低泄露风险。
2.  **Base URL**：
    *   **推荐新域名**：为提升稳定性和性能，建议使用业务空间专属域名格式 `https://{WorkspaceId}.{Region}.maas.aliyuncs.com/compatible-mode/v1`。
    *   **地域映射**：
        *   北京：`cn-beijing`
        *   新加坡：`ap-southeast-1`
        *   弗吉尼亚：`us-east-1`
        *   东京：`ap-northeast-1`
    *   **旧域名**：`dashscope.aliyuncs.com` 仍可用，但官方强烈建议迁移至上述新域名。
3.  **Model Name**：替换为百炼支持的模型名称，如 `qwen-plus`, `qwen-max`, `qwen3-vl-plus`, `text-embedding-v4` 等。

## 使用方式示例

### Python (OpenAI SDK)

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 请替换 {WorkspaceId} 为您的实际业务空间 ID
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}]
)
print(completion.choices[0].message.content)
```

### LangChain (Python)

```python
from langchain_openai import ChatOpenAI
import os

llm = ChatOpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
    model="qwen-plus"
)
response = llm.invoke("你是谁？")
print(response.content)
```

## 限制与注意事项

> **注意**：**API Key 地域绑定**。百炼 API Key 按地域创建，调用某个地域的 Endpoint 时，必须使用在同一地域创建的 API Key。例如，使用北京地域的 Key 调用弗吉尼亚地域的 Endpoint 会返回 HTTP 401 错误 (`invalid_api_key`)。

> **注意**：**Responses API 路径变更**。旧版路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，请务必迁移至新版路径 `/compatible-mode/v1/responses`。同样，Conversations API 也需从旧路径迁移至 `/compatible-mode/v1/conversations`。

> **注意**：**思考模式成本**。部分模型（如 qwen3.8, qwen3.7 系列）默认开启思考模式，会产生额外的思考 Tokens 导致成本增加。若需控制成本，建议在请求中显式设置 `enable_thinking: false`。在 Batch 场景下，该参数需放在 JSONL 文件的 `body` 顶层，而非 `extra_body` 中。

> **注意**：**Embedding 稀疏向量限制**。[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)目前不支持稀疏向量输出。若使用 `text-embedding-v4` 且需要 `output_type=sparse`，请改用 DashScope 原生接口，否则兼容接口虽返回 200 但 embedding 结果为空。

> **注意**：**三方直供模型可用性**。DeepSeek、Kimi 等三方直供模型仅在中国站华北2（北京）地域可用，且需在控制台单独开通服务后方可调用。

## 来源文档

- [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/toolkits-and-frameworks)
- [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-of-openai-with-dashscope)
- [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-compatible-with-openai)
- [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-with-openai-responses-api)
- [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-file-interface)
- [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-interfaces-compatible-with-openai)
- [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-batch-chat)
- [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-interfaces-compatible-with-openai)
- [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-conversations)
- [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) · [官网](https://help.aliyun.com/zh/model-studio/use-bailian-in-langchain)


