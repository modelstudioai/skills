# OpenAI 兼容接口

OpenAI 兼容接口是百炼平台提供的一套标准化 REST API 协议，完全遵循 OpenAI v1 API 的路径、请求/响应结构、参数命名与语义规范（如 `/chat/completions`、`/embeddings`、`/files`、`/batches` 等），使开发者能**零改造复用现有 OpenAI SDK（Python/Node.js/Java/Go）和生态工具（LangChain、LlamaIndex、Postman、VS Code 插件等）**，无缝调用百炼托管的 Qwen 系列模型及多模态能力。

## 在百炼平台的不同场景中，这个概念如何使用

- **快速迁移与原型验证**：已有 OpenAI 项目只需替换 `OPENAI_API_KEY` 和 `OPENAI_BASE_URL` 环境变量（或客户端配置），即可直接调用 `qwen-plus`、`qwen-max`、`qwen-vl` 等模型，无需重写业务逻辑。
- **多模态应用开发**：通过 OpenAI 兼容的 `chat/completions` 接口，以标准 `messages` 数组传入 `image_url`（支持 `detail`/`max_pixels`）、`video_url` 或 `input_audio`，调用 `qwen3-vl-plus`、`qwen4-max` 等支持视觉/音视频的模型。
- **结构化输出与批量处理**：使用 `response_format={"type": "json_object"}` 获取 JSON 格式响应；通过 `/batches` 接口提交异步批量请求（支持文件输入模式），适用于数据清洗、内容提取等规模化任务。
- **工具链集成**：LangChain 用户可直接使用 `BailianChatModel` 封装类；CLI 工具（如 Codex、Qwen Code）和 IDE（VS Code）通过配置 `base_url` 和 `model` 即可接入，无需额外适配层。
- **统一网关路由**：所有 OpenAI 兼容请求均经由百炼统一网关分发，底层实际调用的模型由 `model` 参数精确指定，实现协议抽象与模型能力解耦。

## 关键参数和配置

- **`base_url`（必需）**  
  固定格式：`https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1`（推荐业务空间专属域名）或 `https://dashscope.aliyuncs.com/compatible-mode/v1`（共享域名）。  
  ⚠️ 必须与 API Key 所属地域（如 `cn-beijing`）和计费方案（[Token](token.md) Plan / 按量计费 / Coding Plan）严格匹配，否则返回 `401 InvalidApiKey`。

- **`api_key`（必需）**  
  使用百炼控制台生成的 **DashScope API Key**（形如 `sk-xxx-dashscope`），非 OpenAI Key。需通过环境变量 `OPENAI_API_KEY` 设置，或显式传入 SDK Client。

- **`model`（必需）**  
  填写百炼官方模型 ID（区分大小写），例如 `qwen-plus`、`qwen3.8-max`、`qwen3-vl-plus`、`qwen3.7-text-embedding`。  
  ❌ 不接受 `gpt-4o` 等 OpenAI 模型名；✅ 模型支持范围因接口而异（如 `qwen-audio` 仅支持 DashScope 原生协议，不支持 OpenAI 兼容接口）。

- **核心请求参数（按接口）**  
  - `chat/completions`：`messages`（标准 OpenAI 消息数组）、`temperature`、`top_p`、`max_tokens`、`stream`（流式必开）、`response_format`（仅支持 `{"type": "json_object"}`）。  
  - `embeddings`：`input`（字符串或字符串数组）、`model`（如 `qwen3.7-text-embedding`）。  
  - `files` / `batches`：`file`（上传）、`input_file_id`（批处理）、`purpose`（取值 `fine-tune`/`batch`/`file-extract`）。

- **不支持的 OpenAI 参数**  
  `stream_options`、`parallel_tool_calls`、`response_format` 的旧式字符串语法（如 `"json_object"`）、`tool_choice`（工具调用需用 Responses 接口）等非标准扩展参数均被忽略。

## 面向开发者，简洁实用

- ✅ **立即上手**：安装最新版 OpenAI SDK（如 `pip install openai==1.45.0`），设置环境变量后一行代码调用：
  ```bash
  export OPENAI_API_KEY="sk-xxx-dashscope"
  export OPENAI_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
  ```
  ```python
  from openai import OpenAI
  client = OpenAI()
  response = client.chat.completions.create(
      model="qwen-plus",
      messages=[{"role": "user", "content": "你好"}],
      temperature=0.7
  )
  print(response.choices[0].message.content)
  ```

- ✅ **多模态示例（图片理解）**：
  ```python
  response = client.chat.completions.create(
      model="qwen3-vl-plus",
      messages=[
          {"role": "user", "content": [
              {"type": "text", "text": "图中有什么？"},
              {"type": "image_url", "image_url": {"url": "https://example.com/cat.jpg", "detail": "high"}}
          ]}
      ]
  )
  ```

- ⚠️ **避坑提示**：
  - 流式模型（如思考模式）必须传 `stream=True`，否则报错 `This model only support stream mode`；
  - 视频/音频文件需提前上传至百炼并获取 `file_id`，再通过 `input_video`/`input_audio` 字段引用；
  - 批处理（`/batches`）最大并发数为 10，单 batch 最多 1000 请求；
  - 所有兼容接口限流策略以百炼控制台配置为准，不继承 OpenAI 的 rate limit。

- 🔗 **延伸参考**：  
  - [OpenAI 兼容 Chat 接口详细文档](../../raw/model-api-reference/qwen-api-reference/qwen-api-via-openai-chat-completions.md)  
  - [LangChain 集成指南](../../raw/toolkits-and-frameworks/use-bailian-in-langchain.md)  
  - [文件管理（OpenAI 兼容版）](../../raw/toolkits-and-frameworks/openai-file-interface.md)

## 关联主题页

- [preparations](../api/preparations.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [file management api](../api/file-management-api.md)


