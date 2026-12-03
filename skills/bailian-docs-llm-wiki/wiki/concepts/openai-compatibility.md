# OpenAI 兼容接口

OpenAI 兼容接口是百炼平台提供的一组标准化 REST API，严格遵循 OpenAI 官方 API 协议规范（如 `/v1/chat/completions`、`/v1/embeddings` 等路径与请求/响应结构），使开发者无需修改代码逻辑即可将现有基于 OpenAI SDK 的应用（如 `openai==1.0+`）快速迁移到百炼托管的 Qwen 系列模型上。

## 在百炼平台的不同场景中，这个概念如何使用

- **CLI 工具调用**：`bl text chat` 命令默认启用 OpenAI 兼容的 Chat Completions 协议；配合 `--prime` 可启用 Prime Endpoint 专属路由，提升稳定性与低延迟；`--model qwen3.8-max` 等参数直接映射为 OpenAI 请求中的 `model` 字段。
- **SDK 集成开发**：Python、Node.js 等语言可直接使用标准 `openai` 客户端库，只需将 `base_url` 指向百炼兼容地址（如 `https://dashscope.aliyuncs.com/compatible-mode/v1`），并传入百炼 API Key。
- **LangChain 等框架接入**：通过 `BailianChatModel` 或 `BailianEmbeddings` 封装类，自动复用 OpenAI 兼容协议，无缝替换 `ChatOpenAI`/`OpenAIEmbeddings`，省去适配层开发。
- **客户端工具对接**：Qoder、Qwen Code、VS Code 插件等主流 AI 编程工具，只要支持 OpenAI Chat Completions 协议，均可配置百炼 `base_url` 和对应计费方案的 API Key 直接调用。
- **RAG 与向量检索链路**：`/v1/embeddings` 接口支持 `qwen3.7-text-embedding` 等模型，用于生成文本向量；`/v1/rerank`（虽非 OpenAI 原生，但路径与参数设计保持风格一致）配合 Embedding 实现端到端语义检索。

> ⚠️ 注意：OpenAI 兼容接口**不支持 streaming 中的 `delta` 增量字段解析**，流式响应仅返回完整 `choices[0].message.content`；多模态图像输入需使用 `image_url`（非 DashScope 原生的 `image` 字段）；Qwen-Audio 等特定模型**不在此协议支持范围内**。

## 关键参数和配置

| 参数 | 必填 | 说明 | 示例值 |
|------|------|------|--------|
| `model` | ✅ | 百炼平台注册的模型 ID，**不可使用 OpenAI 别名**（如 `gpt-4`） | `"qwen3.8-max"`, `"qwen-vl"`, `"qwen3.7-text-embedding"` |
| `api_key` | ✅ | 百炼平台生成的 API Key（按计费方案隔离，Token Plan / Coding Plan / 按量计费 Key 不可混用） | `"sk-xxx"`（长度 32+ 字符） |
| `base_url` | ✅ | 协议入口地址，**必须匹配所选计费方案与地域** | Token Plan: `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`<br>按量计费（Workspace）: `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`<br>通用兼容地址: `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| `messages` | ✅（chat） | 标准 OpenAI 消息数组，`role` 仅支持 `"system"`/`"user"`/`"assistant"` | `[{"role":"user","content":"你好"}]` |
| `max_output_tokens` | ❌（可选） | 显式限制输出长度（部分模型支持，如 `qwen4-max` 最高支持 262144） | `131072` |
| `reasoning_effort` | ❌（仅 Responses API） | 控制思考强度（`none`/`low`/`medium`/`high`），影响推理 token 计费 | `"high"` |
| `store` | ❌（Responses API） | 设为 `true` 后，返回的 `response_id` 才可用于后续查询或删除 | `true` |

> 🔑 提示：所有 OpenAI 兼容接口均要求 `Authorization: Bearer <api_key>` 请求头；`workspace-id` 通过 `base_url` 中的子域名隐式传递（如 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），**不再需要单独传参**。

## 面向开发者，简洁实用

- ✅ **即开即用**：安装 `pip install openai`，5 行代码完成迁移：
  ```python
  from openai import OpenAI
  client = OpenAI(api_key="sk-xxx", base_url="https://dashscope.aliyuncs.com/compatible-mode/v1")
  resp = client.chat.completions.create(model="qwen-plus", messages=[{"role":"user","content":"Hello"}])
  print(resp.choices[0].message.content)
  ```

- ✅ **统一调试**：所有兼容接口共用同一套错误码体系（如 `401 Unauthorized`、`429 Rate Limited`、`400 Bad Request`），便于统一监控与重试策略。

- ✅ **平滑演进**：当需启用联网搜索、工具调用等高级能力时，可无缝切换至 `/v1/responses`（OpenAI 兼容 Responses API），保持相同鉴权与路由机制，仅需调整 endpoint 和参数（如添加 `previous_response_id`）。

- ❌ **避坑提醒**：
  - 不要尝试在 OpenAI 兼容接口中传入 `seed`、`logprobs`、`top_logprobs` 等百炼暂不支持的字段（将导致 400 错误）；
  - 图像输入请确保 `image_url` 指向公网可访问 URL（本地路径需先上传至临时存储）；
  - 批处理（`/v1/batches`）当前**仅支持 `chat/completions` 类型**，不支持 `embeddings` 批任务。

如需查看实时支持的模型列表，请访问控制台「模型服务」页，或运行 `bl model list --protocol openai`。

## 关联主题页

- [capabilities](../guides/capabilities.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [vector and sort](../api/vector-and-sort.md)


