# toolkits and frameworks

阿里云百炼提供多套 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)工具包与框架，覆盖文本生成、多模态理解、向量嵌入、批量推理、对话管理等核心场景。开发者可复用现有 OpenAI SDK 代码，仅需调整 `base_url`、`api_key` 和模型名称即可快速迁移；同时支持 LangChain 等主流生态框架的原生集成。所有接口均基于业务空间专属域名（`{WorkspaceId}.<region>.maas.aliyuncs.com`）提供更高性能与稳定性。

## 支持的模型/功能

- **文本与智能体**：`qwen4-max`、`qwen3.8-max`、`qwen3.7-plus` 等全系列千问模型，支持 Chat Completions、Responses（内置联网搜索/代码解释器等工具）、Conversations（上下文自动管理）三类接口 [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)。
- **多模态**：`qwen3-vl-plus`、`QVQ`、`Qwen-OCR` 支持图像理解；`qwen3.5-omni-plus` 支持音视频输入；`qwen3.5-omni-flash` 支持实时流式 Omni 处理 [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md)。
- **向量嵌入**：`text-embedding-v4`、`qwen3.7-text-embedding` 等 6 款模型，支持最高 128K [Token](../concepts/token.md) 输入与多维度输出，但**不支持稀疏向量（`output_type=sparse`）** [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md)。
- **文件与批量处理**：`Qwen-Long`（长文档问答）、`Qwen-Doc-Turbo`（结构化提取）、`batch-test-model`（链路验证）等，支持 `.jsonl` 批量请求与 `.txt`/`.pdf`/`.docx` 等 10+ 格式文件上传 [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)。
- **三方模型直供**：DeepSeek（SiliconFlow/快手万擎）、Kimi（月之暗面）、GLM（智谱）、MiniMax（稀宇科技）等仅在中国站华北2（北京）地域可用，且需在控制台单独开通服务 [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)。

> **注意**：文档 2（Responses API）与文档 1（Chat Completions）对 `qwen3.8-omni-flash` 的能力描述存在差异——文档 2 明确其支持音视频输入，而文档 1 未提及该能力；实际以文档 2 为准，因其为 Omni 专用接口演进版本。

## 关键参数

| 参数 | 说明 | 示例值 |
|------|------|--------|
| `base_url` | 必填，**必须使用业务空间专属域名**，不可继续使用旧版 `dashscope.aliyuncs.com` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| `model` | 必填，模型名需严格匹配支持列表，大小写敏感 | `qwen4-max`, `qwen3-vl-plus`, `text-embedding-v4` |
| `purpose`（文件接口） | 必填，决定文件用途：`file-extract`（文档分析）、`batch`（批量推理）、`fine-tune`（调优） | `"file-extract"` |
| `enable_thinking`（Batch） | 可选，控制是否启用思考模式；`qwen3.5+` 系列默认开启，显式设为 `false` 可降本 | `{"enable_thinking": false}`（须与 `model` 同级） |
| `dimensions`（Embedding） | 可选，仅 `text-embedding-v3/v4` 支持，指定向量维度 | `{"dimensions": 1024}` |

> **注意**：文档 5（Batch 文件）与文档 6（Batch Chat）对超时时间的约定不一致——文档 6 明确最长等待时间为 3600 秒（1 小时），而文档 5 未定义上限；实际调用应以文档 6 的 3600 秒为准。

## 使用方式

1. **SDK 初始化**：  
   ```python
   from openai import OpenAI
   client = OpenAI(
       api_key=os.getenv("DASHSCOPE_API_KEY"),  # 建议配置环境变量
       base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1"
   )
   ```

2. **接口调用示例**：  
   - **Chat Completions（流式）**：`client.chat.completions.create(model="qwen4-max", messages=[...], stream=True)`  
   - **Responses（简化上下文）**：`client.responses.create(model="qwen4-max", input="你好")`  
   - **Embedding（单文本）**：`client.embeddings.create(model="text-embedding-v4", input="hello")`  
   - **Conversations（会话管理）**：`client.conversations.create(items=[{"role":"system","content":"..."}])`  
   - **Files（上传）**：`client.files.create(file=Path("doc.pdf"), purpose="file-extract")`  

3. **LangChain 集成**：  
   - OpenAI 方式（部分模型）：`from langchain_openai import ChatOpenAI`  
   - DashScope 原生方式（全模型支持）：`from langchain_community.chat_models.tongyi import ChatTongyi`  
   详见 [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md)。

## 限制和注意事项

- **地域绑定**：API Key 与 `base_url` 所属地域必须严格一致（如北京 Key 仅能调用北京 endpoint），跨地域将返回 `invalid_api_key` 错误 [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)。
- **域名迁移强制要求**：旧域名 `dashscope.aliyuncs.com` 已逐步停用，Responses API 旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，必须迁移至新业务空间域名 [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md)。
- **文件配额**：总文件数 ≤ 10,000 个，总大小 ≤ 100 GB；单文件上传限制因 `purpose` 而异：`file-extract` 最大 150 MB，`batch` 最大 500 MB，`fine-tune` 最大 300 MB [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)。
- **模型能力差异**：`Qwen-Audio` 不支持 OpenAI 兼容协议；多模态 Embedding（如 `qwen3-vl-embedding`）不支持 OpenAI 接口；`qwen3.5-omni-plus` 在 Batch 场景下不支持语音输出 [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)。
- **错误处理**：鉴权失败统一返回 `invalid_api_key`（非密钥失效，而是地域不匹配）；Embedding 接口传入不支持的 `output_type=sparse` 将静默返回空 embedding 而非报错 [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md)。

## 来源文档

- [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)
- [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md)
- [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md)
- [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)
- [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md)
- [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md)
- [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md)
- [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md)
- [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md)


