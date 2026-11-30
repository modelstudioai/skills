# preparations

在调用百炼模型服务前，开发者需完成 API Key 获取与配置、SDK 安装、Base URL 选择等基础准备。这些步骤直接影响鉴权、路由、功能可用性及错误排查效率，是所有模型调用的前提。

## 支持的模型/功能

百炼支持通过 DashScope 原生 SDK 和 [OpenAI 兼容接口](../concepts/openai-compatibility.md)调用全系列模型，包括文本生成（如 `qwen-plus`、`qwen-max`）、多模态（`qwen3-vl-plus`）、图像/视频生成（`wanx2.1-t2i-turbo`、`wan3.0-video`）、语音识别与合成（`paraformer-v2`、`cosyvoice-v3-flash`）、向量与重排序（`qwen3.7-text-embedding`、`bge-reranker-v2-m3`）等。部分模型具备专属能力约束，例如：
- `qwen3-vl-plus` 等 VL 模型要求 `messages.content` 中 image/text 部分结构严格符合 [多模态对话](../../model-user-guide/model-experience/multimodal-model/multimodal-conversation.md) 规范；
- 思考模式（`enable_thinking=true`）仅支持[流式输出](../concepts/streaming.md)，且必须同时设置 `incremental_output=true`，否则返回 `InvalidParameter` 错误 [错误码](../../raw/model-api-reference/preparations/error-code.md)；
- `deepseek-v4-pro` 等部分模型仅支持流式调用，非流式请求会触发 `This model only support stream mode` 错误。

> **注意**：文档 5 中列出的 DashScope Python SDK 1.x 接口（如 `Generation.call`、`MultiModalConversation.call`）已进入冻结维护，**新项目必须使用 SDK 2.0**（`client.chat.completions.create` 等），否则将无法调用新版模型或能力。1.x 与 2.0 在同一包内并存，但行为差异显著，详见 [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)。

## 关键参数

核心参数分为三类：  
**1. 鉴权与路由参数**：`DASHSCOPE_API_KEY`（必需）、`DASHSCOPE_HTTP_BASE_URL` 或 `workspace`+`region`（必需，需与 API Key 所属地域和计费方案匹配）。Base URL 必须与 API Key 同一地域且同属按量付费/Token Plan 等方案，否则返回 `401 InvalidApiKey` [错误码](../../raw/model-api-reference/preparations/error-code.md)。  
**2. 模型通用参数**：`model`（模型名，如 `qwen-plus`）、`messages`（对话历史，格式需严格匹配模型类型）、`stream`（布尔值，控制是否[流式输出](../concepts/streaming.md)）、`max_tokens`（范围 `[1, 模型最大输出 Token]`）、`temperature`（`[0.0, 2.0)`）、`top_p`（`(0.0, 1.0]`）、`top_k`（`≥0` 整数）。  
**3. 模型专属参数**：如 `enable_search`（仅支持联网搜索的模型可用）、`thinking_budget`（思考链长度，需为正整数且 ≤ 模型上限）、`image_url`（需公网可访问且直出图片内容）。无效参数组合（如对不支持思考模式的模型设 `enable_thinking=true`）将导致 `400 InvalidParameter`。

## 使用方式

1. **获取并配置 API Key**：在控制台对应地域的 [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) 页面创建，注意地域隔离原则；推荐配置为环境变量 `DASHSCOPE_API_KEY`，Linux/macOS 使用 `export DASHSCOPE_API_KEY=...`，Windows 使用 `setx` 或 PowerShell 的 `[Environment]::SetEnvironmentVariable`。  
2. **安装 SDK**：Python 项目推荐安装 `dashscope>=2.0.1`（生产环境）或 `dashscope[acli]`（含 SDK Expert 排障工具）；Java/Node.js/Go 等语言可通过官方 OpenAI SDK 或 DashScope Java SDK 调用，详见 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)。  
3. **选择 Base URL**：生产环境优先选用业务空间专属域名（`https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1`），测试可选试用域名；DashScope 域名（`dashscope.aliyuncs.com`）仍可用但建议迁移。域名路径需与调用协议匹配（`/compatible-mode/v1` 用于 OpenAI 兼容，`/api/v1` 用于原生接口）。  
4. **发起调用**：使用 SDK 构造客户端（如 `client = dashscope.Client(api_key=..., workspace=..., region=...)`），调用对应方法（如 `client.chat.completions.create(...)`）。调试阶段可启用 [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)，通过自然语言提问自动生成校验过版本的可运行代码或诊断报错根因。

## 限制和注意事项

- **地域与密钥绑定**：API Key 与地域强绑定，华北2（北京）的 Key 无法调用新加坡地域模型，Base URL 必须与 Key 所属地域一致，否则 `401`。  
- **配额与限流**：免费额度耗尽或并发/TPM 超限时返回 `429 Throttling.RateQuota` 或 `Throttling.AllocationQuota`，需降频、申请配额或检查账户状态 [错误码](../../raw/model-api-reference/preparations/error-code.md)。  
- **安全实践**：**严禁在客户端（浏览器、移动端）硬编码长期 API Key**；敏感环境应使用临时 API Key（最长 1800 秒）；服务端部署需通过 `systemd EnvironmentFile` 或容器 Secret 注入，避免明文写入代码。  
- **环境变量生效问题**：IDE/终端需重启才能加载新环境变量；`sudo` 默认不继承变量，应使用 `sudo -E`；服务管理器（如 systemd）需在 service 文件中显式声明 `EnvironmentFile`。  
- **模型上下文限制**：输入 Token 超出模型最大上下文（如 `context_length_exceeded` 错误）时，需截断或拆分输入，并为输出预留足够 Token 空间。

## 来源文档

- [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)
- [错误码](../../raw/model-api-reference/preparations/error-code.md)
- [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)
- [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)
- [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)
- [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)


