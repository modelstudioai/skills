# toolkits and frameworks

阿里云百炼平台提供了丰富的工具包与框架支持，旨在帮助开发者无缝迁移现有应用并简化大模型集成流程。核心能力包括对 OpenAI 标准接口（Chat、Responses、Vision、File、Batch、Embedding、Conversations）的全面兼容，以及对 LangChain 等主流开发框架的原生支持。通过这些标准化接口，开发者仅需调整 API Key、Base URL 和模型名称即可快速接入通义千问及其他第三方模型服务。

## 支持的模型与功能

百炼平台的工具包覆盖了从基础对话到复杂智能体构建的全链路需求，不同接口对应的模型支持范围有所差异：

*   **OpenAI Chat 兼容**：支持 Qwen 系列（Max/Plus/Flash/Long/VL/Coder/Omni）、DeepSeek、Kimi、GLM 及 MiniMax 等模型。适用于大多数标准文本生成和多模态场景 [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)。
*   **OpenAI Responses 兼容**：作为 Chat Completions 的演进版本，重点支持具备 Agent 能力的模型（如 `qwen4-max`, `qwen3.8-max` 等）。该接口内置联网搜索、代码解释器等工具，适合构建复杂智能体 [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md)。
*   **OpenAI Vision 兼容**：专门针对视觉理解任务，支持 Qwen-VL 和 Qwen-OCR 模型，允许通过 `image_url` 或 Base64 传入图像数据。
*   **OpenAI Embedding 兼容**：支持 `text-embedding-v1` 至 `v4` 以及 `qwen3.7-text-embedding` 系列向量模型，用于语义检索和相似度计算。
*   **LangChain 集成**：通过 `langchain_openai` 或 `langchain_community` (DashScope) 模块，支持 Python、JavaScript 和 Java 环境下的聊天模型调用 [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md)。

## 关键参数与服务地址

在使用各兼容接口时，正确配置服务地址（Base URL）和认证信息是成功调用的前提。

### 服务地址 (Base URL)
百炼已推出业务空间专属域名以提升稳定性和性能，建议优先使用以下格式：
*   **华北2（北京）**：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`
*   **新加坡**：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1`
*   **美国（弗吉尼亚）**：`https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1`

> **注意**：旧版通用域名 `https://dashscope.aliyuncs.com` 仍可用，但官方强烈建议迁移至包含 `{WorkspaceId}` 的新域名以获取更优的服务体验。此外，Responses API 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，必须使用新版路径 `/compatible-mode/v1/responses`。

### 认证与地域绑定
*   **API Key**：需通过环境变量 `DASHSCOPE_API_KEY` 配置或在代码中传入。
*   **跨地域限制**：API Key 与地域严格绑定。例如，使用北京地域创建的 API Key 调用弗吉尼亚地域的 Endpoint 会导致 HTTP 401 错误 (`invalid_api_key`)。请在目标地域的控制台创建对应的 API Key。

### 特殊参数说明
*   **Responses API**：支持 `previous_response_id` 参数以实现简化的上下文管理，无需手动拼接完整消息历史。
*   **Batch 场景**：对于 `qwen4`、`qwen3.8` 等默认开启思考模式的模型，建议在 JSONL 请求体的顶层显式设置 `enable_thinking` 参数（`true`/`false`），以控制成本。
*   **Embedding**：[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)不支持稀疏向量输出。若需使用 `output_type=sparse`，请改用 DashScope 原生接口。

## 使用方式

### 1. OpenAI SDK 调用示例
以 Chat 接口为例，只需初始化客户端并指定 `base_url` 和 `model`：

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}]
)
print(completion.choices[0].message.content)
```

### 2. Batch 批量处理
对于非实时性要求高的任务，可使用 Batch File API 或 Batch Chat API。
*   **Batch File**：上传 JSONL 文件，异步处理，费用为实时的 50%。
*   **Batch Chat**：同步调用但享受折扣，端点为 `https://batch.dashscope.aliyuncs.com/compatible-mode/v1`，默认超时时间 3600 秒 [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md)。

### 3. LangChain 集成
Python 环境下可通过 `ChatOpenAI` 类直接对接百炼服务：

```python
from langchain_openai import ChatOpenAI
import os

llm = ChatOpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
    model="qwen-plus"
)
response = llm.invoke("你是谁？")
```

## 限制和注意事项

*   **文件上传配额**：百炼存储空间最大支持 10,000 个文件，总大小不超过 100 GB。单个文档分析文件最大 150 MB，Batch 输入文件最大 500 MB，微调数据集文件最大 300 MB [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)。
*   **模型兼容性差异**：并非所有模型都支持所有 OpenAI 兼容特性。例如，Responses API 的 Agent 内置工具仅对列表中的特定模型完全开放；多模态 Embedding 模型不支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)。
*   **Token 限制**：在 Batch 场景下，部分高级模型（如 `qwen4-max`）单次请求上下文 Token 数最大支持 256K，且 Omni 模型不支持语音输出。
*   **调试建议**：遇到 404/401/403 错误时，请首先检查 Base URL 是否正确、API Key 是否与地域匹配，以及是否使用了已废弃的旧版路径。

## 来源文档

- [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/toolkits-and-frameworks)
- [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-with-openai-responses-api)
- [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-of-openai-with-dashscope)
- [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-compatible-with-openai)
- [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-file-interface)
- [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-interfaces-compatible-with-openai)
- [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-interfaces-compatible-with-openai)
- [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-conversations)
- [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) · [官网](https://help.aliyun.com/zh/model-studio/use-bailian-in-langchain)
- [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-batch-chat)


