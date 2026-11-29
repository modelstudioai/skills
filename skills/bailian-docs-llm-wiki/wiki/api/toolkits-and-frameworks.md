# toolkits and [frameworks](frameworks.md)

阿里云百炼提供多套 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)工具包与框架，覆盖文本生成、多模态理解、向量化、批量推理、对话管理等核心场景。开发者可复用现有 OpenAI 生态代码（如 SDK、LangChain 集成），仅需调整 `base_url`、`api_key` 和模型名称即可快速迁移。所有接口均支持主流编程语言（Python/Node.js/Java/Go/C#）及 HTTP 直调。

## 支持的模型/功能

- **文本生成**：`qwen4-max`、`qwen3.8-max`、`qwen3.7-plus` 等全系列 Qwen 文本模型，支持 Chat Completions、Responses（含内置工具）、Conversations（会话管理）三类接口 [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)。
- **多模态理解**：`qwen3-vl-plus`、`QVQ`、`Qwen-OCR` 支持图像/视频/文档输入，兼容 OpenAI Vision 协议 [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md)。
- **向量嵌入**：`text-embedding-v4`、`qwen3.7-text-embedding` 等 7 款 Embedding 模型，支持多维度、多语种文本向量化，但**不支持稀疏向量输出**（该参数被忽略）[OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md)。
- **文件处理**：`Qwen-Long`、`Qwen-Doc-Turbo` 支持通过 `file_id` 进行长文档问答与结构化提取；`batch` purpose 文件可用于批量推理任务 [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)。
- **批量推理**：提供两种模式——单请求同步 Batch Chat（`/chat/completions` endpoint）和文件驱动 Batch（JSONL 输入），成本均为实时调用的 50% [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md)、[OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md)。
- **对话状态管理**：Conversations API 提供跨设备会话持久化能力，配合 Responses API 的 `previous_response_id` 实现无状态上下文注入 [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md)。

> **注意**：文档 1 中列出的 `Qwen-Audio` 明确声明“不支持 OpenAI 兼容协议”，而文档 6 的适用范围表格中却将 `qwen3.5-omni-plus` 列为支持 Batch 的“全模态”模型。由于 `qwen3.5-omni-plus` 属于 Omni 系列（含音频能力），其实际是否支持 OpenAI 兼容需以控制台开通状态为准，建议优先参考 [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) 中对多模态模型的明确限制。

## 关键参数

| 参数 | 说明 | 示例值 |
|------|------|--------|
| `base_url` | 必填，服务端点地址，**必须匹配 API Key 所在地域** | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| `model` | 必填，模型名称，需严格匹配支持列表 | `qwen4-max`, `qwen3-vl-plus`, `text-embedding-v4` |
| `workspace_id` | 必填，业务空间 ID，从控制台获取，用于构造 `base_url` | `ws-abc123xyz` |
| `purpose`（文件接口） | 必填，指定文件用途：`file-extract`（文档分析）、`batch`（批量任务）、`fine-tune`（调优） | `"file-extract"` |
| `enable_thinking`（Batch） | 可选，控制思考模式开关（影响 token 计费），须与 `model` 同级传入 | `false` |
| `dimensions`（Embedding） | 可选，仅 `text-embedding-v3/v4` 支持，指定向量维度 | `1024` |

## 使用方式

1. **配置环境**：安装对应 SDK（如 `pip install -U openai langchain_openai`），并将 `DASHSCOPE_API_KEY` 配置到环境变量；
2. **初始化客户端**：设置 `base_url` 为对应地域的专属域名（强烈推荐使用 `{WorkspaceId}` 格式新域名，性能与稳定性更优），例如：
   ```python
   from openai import OpenAI
   client = OpenAI(
       api_key=os.getenv("DASHSCOPE_API_KEY"),
       base_url="https://ws-xxx.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
   )
   ```
3. **调用接口**：
   - Chat：`client.chat.completions.create(model=..., messages=...)`
   - Responses：`client.responses.create(model=..., input=...)`
   - Embeddings：`client.embeddings.create(model=..., input=...)`
   - Files：`client.files.create(file=..., purpose="file-extract")`
   - Batch：`client.batches.create(input_file_id=..., endpoint="/v1/chat/completions", completion_window="24h")`
   - Conversations：`client.conversations.create(items=[...])`
4. **LangChain 集成**：推荐使用 `langchain_openai.ChatOpenAI`（兼容部分模型）或 `langchain_community.chat_models.tongyi.ChatTongyi`（支持全部模型）[在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md)。

## 限制和注意事项

- **地域绑定**：API Key 与 `base_url` 地域必须严格一致，跨地域调用返回 `invalid_api_key`（HTTP 401），而非权限错误 [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)。
- **域名迁移**：旧域名 `dashscope.aliyuncs.com` 已逐步淘汰，新业务**必须使用 `{WorkspaceId}` 格式专属域名**，否则可能遭遇性能下降或未来不可用风险。
- **文件配额**：文件上传服务总容量上限 100 GB，最多 10,000 个文件，无有效期限制，超限后上传失败 [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)。
- **Batch 超时**：Batch Chat 单次请求最长等待 3600 秒（1 小时），超时断连；Batch File 任务最长执行窗口为 `completion_window`（最大 24 小时）。
- **模型能力差异**：非阿里云直供模型（如三方 DeepSeek、Kimi）仅支持基础 Chat Completions，**不支持 Responses 内置工具、Conversations 会话管理等高级功能** [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md)。
- **流式响应**：Vision 接口的 `QVQ` 模型**仅支持[流式输出](../concepts/streaming-output.md)**，非流式调用将失败 [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md)。

## 来源文档

- [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)
- [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md)
- [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md)
- [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)
- [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md)
- [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md)
- [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md)
- [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md)
- [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md)


