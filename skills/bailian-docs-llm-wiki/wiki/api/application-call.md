# application call

百炼平台支持通过 API 调用已发布的应用（智能体、工作流），提供 DashScope 原生接口和 OpenAI 兼容的 Responses API 两种协议。开发者可根据场景选择同步或异步调用方式，并通过 HTTP 请求或 SDK 集成到业务系统中。当前应用调用 API 仅适用于华北2（北京）地域。

## 支持的 API 协议与应用类型

百炼应用调用分为两大协议体系：

| 协议 | 适用应用类型 | 特点 |
|------|-------------|------|
| **DashScope API** | 新版智能体（Agent 2.0）、旧版智能体、工作流 | 功能最全面，支持深度思考、视觉理解、记忆库等高级特性 |
| **Responses API**（OpenAI 兼容） | 智能体、工作流 | 可复用 OpenAI SDK 和生态工具，支持同步/异步模式 |

- **新版智能体应用**使用独立的 [新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-d745b325d97fcf2e.md)，额外支持 `enable_thinking`、`image_list`、`file_list`、`model_id` 及内置工具参数（记忆库、知识检索）。
- **旧版智能体与工作流应用**共用 [工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-81f0d3ecfd878b1f.md)，支持 `messages` 多轮对话、`flow_stream_mode` 工作流流式控制等。

> **注意**：新版智能体 API 不支持 `messages` 参数和 `flow_stream_mode`；旧版智能体/工作流 API 不支持 `enable_thinking`、`image_list`、`file_list`、`model_id`。请根据应用类型选择对应文档。

## 前置准备

1. **创建并发布应用**：在[应用管理](https://bailian.console.aliyun.com/#/app-center)页面创建应用并获取 APP ID。
2. **获取 API Key**：通过密钥管理页面获取，建议配置到环境变量 `DASHSCOPE_API_KEY`。
3. **获取 Workspace ID**（按需）：调用子业务空间下的应用时必须提供。详见 [获取APP ID和Workspace ID](../../raw/application-api-reference/application-call/obtain-the-app-id-and-workspace-id.md)。
4. **安装 SDK**（可选）：DashScope SDK（Python/Java）或 OpenAI SDK（Python/Java）。

### 获取凭证要点

- **默认业务空间**的应用仅需 APP ID。
- **子业务空间**的应用需同时提供 APP ID 和 Workspace ID。
- Workspace ID 可通过控制台右上角图标查看，也可用 `bl workspace list` CLI 命令或 `ListWorkspaces` OpenAPI 批量查询。
- RAM 子账号访问业务空间管理页面需要超级管理员权限。

## 调用方式与端点

### DashScope API

```
POST https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion
```

- Python/Java SDK 已默认配置正确 endpoint。
- 在线调试路径：**应用卡片 → 发布 → API 调试**。

### Responses API（OpenAI 兼容）

```
POST https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses
```

SDK `base_url` 配置为：
```
https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/
```

支持同步调用（默认）和异步调用（`background=true`），详见 [同步调用 API 参考](../../raw/application-api-reference/application-call/openai-responses-api/synchronous-call-api-reference.md) 和 [异步调用API参考](../../raw/application-api-reference/application-call/openai-responses-api/asynchronous-call-api-reference.md)。

## 关键参数

### DashScope API 核心参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `app_id` | string | 是 | 应用标识，HTTP 调用时放入 URL |
| `prompt` | string | 是* | 用户输入指令，放入 `input` 对象 |
| `session_id` | string | 否 | 云端对话历史标识，1 小时无请求后失效 |
| `messages` | array | 否 | 多轮对话上下文（仅旧版智能体/工作流），传入后忽略 `prompt` 和 `session_id` |
| `workspace` | string | 否 | 子业务空间 ID，HTTP 通过 Header `X-DashScope-WorkSpace` 传递 |
| `stream` | boolean | 否 | 流式输出，默认 `false`，推荐 `true` |
| `incremental_output` | boolean | 否 | 增量输出，默认 `false`，推荐 `true`，放入 `parameters` 对象 |
| `biz_params` | object | 否 | 自定义变量/插件参数，放入 `input` 对象 |

**新版智能体独有参数：**

| 参数 | 说明 |
|------|------|
| `enable_thinking` | 启用深度思考模式，需配合 `has_thoughts=true` 获取思考过程 |
| `has_thoughts` | 是否返回思考过程（`thoughts` 字段） |
| `image_list` | 图片列表，支持 URL 和 Base64 Data URL |
| `file_list` | 文件 URL 列表 |
| `model_id` | 覆盖应用配置的模型，API 参数优先 |

**工作流独有参数：**

| 参数 | 说明 |
|------|------|
| `flow_stream_mode` | 工作流流式模式：`message_format_plus`（推荐，全节点推送）、`message_format`（指定节点）、`full_thoughts`（默认，不推荐新业务使用） |

### Responses API 核心参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `input` | string/array | 是 | 简单字符串或消息数组（含 `role`、`content`） |
| `stream` | boolean | 否 | 流式输出，默认 `false` |
| `background` | boolean | 否 | 异步模式，默认 `false`；设为 `true` 立即返回任务 ID |

多模态输入通过 `content` 数组传递，支持 `input_text`、`input_image`、`input_file` 类型。

> **注意**：Responses API 的 `pre_response_id` / `conversation_id` 上下文功能尚未支持，多轮对话需在每次请求中传递完整历史消息。这与 DashScope API 的 `session_id` 自动携带云端历史的机制不同。

## 自定义参数传递（biz_params）

通过 `biz_params` 可向应用传递自定义变量：

- **工作流应用**：开始节点的自定义变量直接传递，如 `{"city": "杭州"}`。
- **智能体应用**：
  - `user_prompt_params`：提示词变量，上限 10 个，需先在应用中配置并发布。
  - `user_defined_params`：插件参数，键为 `TOOL_ID`，值为参数对象。
  - `user_defined_tokens`：插件用户级鉴权信息。
- **新版智能体**额外支持内置工具参数：
  - `builtin_tools_agentstudio_memory`：按记忆库覆盖实体 ID（`memory_stores` 数组）。
  - `builtin_tools_search_knowledgebases`：按知识库设置过滤条件（`kb_search_configs` 数组）。

## 异步调用流程（Responses API）

适用于耗时较长的任务，避免请求超时：

1. **创建任务**：`background=true`，获取任务 ID。
2. **轮询状态**：调用 `retrieve(task_id)` 查询，状态包括 `completed`、`failed`、`cancelled`。
3. **获取结果**：任务完成后从 `output` 字段提取结果。

> **注意**：异步调用暂不支持流式输出（`stream=true`）。

## 限制与注意事项

- **地域限制**：所有应用调用 API 当前仅适用于**华北2（北京）**地域。
- **SDK 版本要求**：
  - `messages` 参数：Python ≥ 2.0.1，Java ≥ 2.17.0
  - `flow_stream_mode`：Python ≥ 2.0.1，Java ≥ 2.22.23
  - `enable_thinking`：Java ≥ 2.20.0
  - `file_list`：Python ≥ 2.0.1，Java ≥ 2.21.13
  - `model_id`：Java ≥ 2.19.3
- **session_id 有效期**：连续 1 小时无请求后自动失效。
- **工作流流式输出**：使用 `message_format` 或 `message_format_plus` 时，需在控制台对应节点开启流式输出开关并重新发布应用。`full_thoughts` 模式不推荐新业务使用。
- **嵌套子画布**：`message_format_plus` 模式下，循环/批处理节点的子画布内不能再嵌套循环或批处理节点。
- **API Key 安全**：生产环境中不要将 API Key 硬编码到代码中，建议使用环境变量。

## 来源文档

- [应用调用](../../raw/application-api-reference/application-call.md) · [官网](https://help.aliyun.com/zh/model-studio/application-call)
- [获取APP ID和Workspace ID](../../raw/application-api-reference/application-call/obtain-the-app-id-and-workspace-id.md) · [官网](https://help.aliyun.com/zh/model-studio/obtain-the-app-id-and-workspace-id)
- [DashScope API](../../raw/application-api-reference/application-call/application-dashscope-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-dashscope-api-reference)
- [工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-81f0d3ecfd878b1f.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-and-workflow-application-api-reference)
- [新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-d745b325d97fcf2e.md) · [官网](https://help.aliyun.com/zh/model-studio/new-agent-application-api-reference)
- [同步调用 API 参考](../../raw/application-api-reference/application-call/openai-responses-api/synchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/synchronous-call-api-reference)
- [异步调用API参考](../../raw/application-api-reference/application-call/openai-responses-api/asynchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/asynchronous-call-api-reference)
- [Responses API](../../raw/application-api-reference/application-call/openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-responses-api)


