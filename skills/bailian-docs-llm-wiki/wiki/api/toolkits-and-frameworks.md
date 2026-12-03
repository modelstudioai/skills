# toolkits and frameworks

阿里云百炼提供多套 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)工具包与框架集成方案，覆盖文本生成、多模态理解、向量化、批量处理、对话状态管理等核心场景。开发者可复用现有 OpenAI 生态代码（如 SDK、LangChain、LangChain4j），仅需调整 `base_url`、`api_key` 和模型名即可快速迁移。所有兼容接口均支持流式响应、Token 统计与标准错误码体系。

## 支持的模型/功能

- **文本生成**：`qwen4-max`、`qwen3.8-max`、`qwen3.7-plus` 等全系列 Qwen 文本模型，支持 `chat/completions`（[OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)）与增强型 `responses`（[OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md)）。
- **多模态理解**：`qwen3-vl-plus`、`QVQ`、`Qwen-OCR` 支持图像输入（[OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md)）；`qwen3.5-omni-plus` 支持音视频输入（见 [Omni 调用指南](../../model-user-guide/model-experience/omni-modal/qwen-omni.md#qwen38-offline)）。
- **向量嵌入**：`text-embedding-v4`、`qwen3.7-text-embedding` 等 6 款 Embedding 模型（[OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md)），但**不支持稀疏向量输出**（传入 `output_type=sparse` 将返回空 embedding）。
- **文件与批量处理**：`Qwen-Long`、`Qwen-Doc-Turbo` 支持文档问答（[OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)）；`batch-test-model` 可用于链路验证（[OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md)）；`qwen-plus` 等模型支持单请求同步批量推理（[OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md)）。
- **对话状态管理**：`conversations` API 提供会话创建、查询与元数据更新能力（[OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md)），配合 `responses` 的 `previous_response_id` 实现跨设备上下文延续。

> **注意**：文档 1 与文档 2 均声明 `qwen4-max` 支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，但文档 2 明确指出“非列表中阿里云百炼直供文本生成模型仅支持基础兼容能力，Agent 能力（内置工具等）受限”，而文档 1 列出的 `qwen4-max` 属于直供模型；文档 9 中 LangChain 的 `ChatOpenAI` 集成说明“只支持阿里云百炼的部分模型”，并指向文档 1 的模型列表，但未明确 `qwen4-max` 是否支持 `function_call` 或 `tool_calls`。实际使用时请以控制台开通状态及 [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) 文档中列出的模型为准。

## 关键参数

- **`base_url`**：必须使用业务空间专属域名（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`），旧域名 `dashscope.aliyuncs.com` 已不推荐（文档 1、2、3、7、8 均强调此迁移要求）。`{WorkspaceId}` 需从控制台获取。
- **`api_key`**：严格按地域绑定（文档 1 明确：“使用北京地域 API Key 调用弗吉尼亚地域 endpoint 会被鉴权拒绝”），不可跨地域混用。
- **`model`**：模型名需与文档中支持列表完全一致（如 `qwen3-vl-plus`，非 `qwen-vl-plus`）；`Qwen-Audio` 明确不支持 OpenAI 兼容协议（文档 1）。
- **`purpose`（文件接口）**：上传文件时必填，取值为 `file-extract`（文档分析）、`batch`（批量任务）、`fine-tune`（调优数据集）（文档 4）。
- **`enable_thinking`（Batch 场景）**：`qwen4`/`qwen3.x` 系列模型默认开启思考模式，需显式设置 `enable_thinking=false` 关闭以避免额外 token 成本（文档 5、6）。
- **`dimensions`（Embedding）**：仅 `text-embedding-v3` 及 `text-embedding-v4` 支持该参数（文档 7）。

## 使用方式

- **SDK 调用**：安装对应 SDK（如 `openai`、`langchain_openai`、`langchain-community`），配置 `base_url` 与 `api_key`，调用标准方法：
  - `client.chat.completions.create()`（Chat）
  - `client.responses.create()`（Responses）
  - `client.embeddings.create()`（Embedding）
  - `client.files.create()`（文件）
  - `client.conversations.create()`（Conversations）
- **HTTP 调用**：构造 `POST` 请求，`Authorization: Bearer $DASHSCOPE_API_KEY`，`Content-Type: application/json`，body 包含 `model` 与输入字段（如 `input`、`messages`）。
- **LangChain 集成**：优先选用 `langchain_openai.ChatOpenAI`（兼容部分模型，见文档 9）或 `langchain_community.chat_models.tongyi.ChatTongyi`（支持全部百炼文本模型）；JavaScript/Java 同理（文档 9）。
- **流式响应**：所有 `chat/completions`、`responses`、`conversations` 接口均支持 `stream=True`，并可通过 `stream_options={"include_usage": True}` 在末尾 chunk 获取 token 统计（文档 1、2、3）。

## 限制和注意事项

- **地域绑定强制**：API Key 与 `base_url` 所属地域必须一致，否则返回 `invalid_api_key`（文档 1）。
- **模型能力差异**：`Qwen-Audio` 不支持 OpenAI 协议（文档 1）；多模态 Embedding 模型（如 `qwen3-vl-embedding`）不支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)（文档 7）；`qwen3.5-omni-plus` 在 Batch 场景下不支持语音输出（文档 5、6）。
- **文件配额**：百炼存储空间上限为 10000 个文件、总大小 100 GB（文档 4）；`file-extract` 单文件 ≤150 MB，`batch` 单文件 ≤500 MB，`fine-tune` 单文件 ≤300 MB（文档 4）。
- **Batch 超时**：`Batch Chat` 默认等待 3600 秒（1 小时），超时断开连接（文档 6）；`Batch File` 任务最长等待时间由 `completion_window` 参数指定（如 `"24h"`）（文档 5）。
- **测试模型限制**：`batch-test-model` 仅限验证链路，文件 ≤1 MB、行数 ≤100、并发 ≤2（文档 5）。
- **URL 迁移时效**：`/api/v2/apps/protocols/compatible-mode/v1/responses` 与 `/api/v2/apps/protocols/compatible-mode/v1/conversations` 已停止维护，必须迁移到 `/compatible-mode/v1/responses` 和 `/compatible-mode/v1/conversations`（文档 2、8）。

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


