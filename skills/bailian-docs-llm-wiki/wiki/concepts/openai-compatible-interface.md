# OpenAI 兼容接口

OpenAI 兼容接口是百炼平台提供的一套标准化 RESTful API 协议层，严格遵循 OpenAI 官方 API 的路径、请求格式、响应结构与错误码体系（如 `/v1/chat/completions`），使开发者能复用现有 OpenAI 生态工具链（如 `openai` Python SDK、LangChain、VS Code 插件等），仅需替换 `base_url` 和 `api_key` 即可快速接入百炼模型能力。

## 在百炼平台的不同场景中，这个概念如何使用

- **CLI 工具调用**：所有 `bl text chat`、`bl omni`、`bl image generate` 等命令底层均通过 OpenAI 兼容接口发起请求；CLI 自动注入 `--workspace-id` 并解析为专属 Endpoint，实现业务空间隔离与权限控制。  
- **SDK 与框架集成**：支持 `openai==1.0+`、`langchain_openai`、`llamaindex` 等主流库，只需配置 `base_url=https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` 即可调用 Qwen 系列文本、多模态、Embedding 等模型。  
- **GUI 客户端接入**：Qoder、千问、Claude Code、OpenCode 等客户端通过 OpenAI 兼容协议连接百炼，自动适配流式响应、Token 统计与会话管理（部分客户端需配合 `conversations` 或 `responses` 接口实现上下文延续）。  
- **Agent 基础设施编排**：`bl knowledge search`、`bl flow-agent call` 等命令在 Workspace 内部路由时，统一转换为 OpenAI 兼容格式转发至 MCP（Model Context Protocol）服务，实现工具调用、RAG 检索等高级能力的协议归一化。  
- **异步与批量任务**：`batch-chat`、`file-extract` 等能力通过扩展 OpenAI 兼容接口（如 `/v1/batch/chat`、`/v1/files`）提供，保持核心字段一致（`model`、`messages`、`purpose`），降低迁移成本。

> ⚠️ 注意：OpenAI 兼容接口**不自动维护对话历史**（需客户端显式传入完整 `messages`），若需上下文自动管理，请选用百炼增强型 `responses` 接口；同时，原生兼容接口**不原生支持 `tool_calls` 字段解析与执行**，工具调用需由客户端自行处理或切换至 `responses` 模式。

## 关键参数和配置

| 参数 | 类型 | 是否必填 | 说明 | 示例值 |
|------|------|----------|------|--------|
| `base_url` | string | ✅ | 必须使用 Workspace 专属域名，旧版 `dashscope.aliyuncs.com` 已弃用 | `https://ws-abc123.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| `api_key` | string | ✅ | 严格绑定地域与计费方案（Token Plan / 按量计费 / Coding Plan），不可混用 | `sk-xxx-tokenplan-personal`（Token Plan）<br>`sk-xxx-dashscope`（按量计费） |
| `model` | string | ✅ | 必须与控制台开通模型完全一致，大小写敏感、版本号精确匹配 | `qwen4-max`, `qwen3-vl-plus`, `text-embedding-v4` |
| `messages` | array | ✅（chat 场景） | 标准 OpenAI 格式：`[{ "role": "user", "content": "..." }]`；多图/音视频需用 `url` 字段传临时文件地址 | `[{"role":"user","content":[{"type":"text","text":"描述这张图"},{"type":"image_url","image_url":{"url":"https://..."}}]}]` |
| `stream` | boolean | ❌（默认 `false`） | 启用 SSE 流式响应；注意部分客户端需额外设置 `Content-Type: text/event-stream` | `true` |
| `workspace_id` | string | ⚠️ 隐式必需 | 虽非 HTTP 请求体字段，但 `base_url` 中的 `{WorkspaceId}` 必须有效，且对应 API Key 需已授权该 Workspace 下的模型 | `ws-abc123`（从控制台获取） |
| `purpose` | string | ✅（文件上传场景） | 文件接口必填，指定用途：`file-extract`（文档解析）、`batch`（批量任务）、`fine-tune`（微调数据集） | `"file-extract"` |

## 面向开发者，简洁实用

- ✅ **快速迁移**：将原有 OpenAI 代码中的 `https://api.openai.com/v1` 替换为百炼 Workspace 专属 `base_url`，更新 `api_key`，即可运行。  
- ✅ **调试建议**：使用 `curl` 直接测试最简请求（附带 `-H "Authorization: Bearer <key>" -H "Content-Type: application/json"`），避免 SDK 封装干扰。  
- ✅ **错误定位**：优先检查 `401 Unauthorized`（API Key 错误/过期/地域不匹配）、`404 Not Found`（model 名错误或未开通）、`429 Too Many Requests`（QPS 超限，需查用量控制台）。  
- ✅ **生产提示**：  
  - 永远使用 `workspace_id` 专属 endpoint，避免共享密钥风险；  
  - 多轮对话务必在客户端拼接完整 `messages`，勿依赖服务端记忆；  
  - 图像/视频等大文件，先调用 `/v1/files` 上传获取临时 URL，再在 `messages` 中引用；  
  - 流式响应需正确处理 SSE 数据块（以 `data:` 开头，空行分隔），推荐使用 SDK 内置 `stream=True` 支持。  

如需工具调用、联网搜索、自动上下文管理等增强能力，请直接选用百炼 `responses` 接口（路径 `/v1/responses`），它在 OpenAI 兼容基础上扩展了 `enable_search`、`previous_response_id`、`tool_choice` 等字段，无需改造业务逻辑即可升级体验。

## 关联主题页

- [capabilities](../guides/capabilities.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [more about models](../api/more-about-models.md)


