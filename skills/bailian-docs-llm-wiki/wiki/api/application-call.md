# application call

百炼平台支持通过 API 调用已发布的智能体应用和工作流应用，提供 DashScope 原生接口和 OpenAI 兼容的 Responses API 两套调用方式。开发者可根据场景选择同步或异步模式，并灵活配置流式输出、多轮对话、多模态输入等能力。本文汇总应用调用的核心参数、使用方式和注意事项。

## 前置准备

调用前需完成以下步骤：

1. **创建并发布应用**：在[应用管理](https://bailian.console.aliyun.com/#/app-center)页面创建智能体或工作流应用，获取 APP ID。
2. **获取 API Key**：通过密钥管理页面获取，建议配置到环境变量 `DASHSCOPE_API_KEY`。
3. **获取 Workspace ID（按需）**：应用位于子业务空间时，需同时提供 Workspace ID。详见 [获取APP ID和Workspace ID](../../raw/application-api-reference/application-call/obtain-the-app-id-and-workspace-id.md)。
4. **安装 SDK（可选）**：DashScope SDK（Python/Java）或 OpenAI SDK。

> **注意**：当前所有应用调用 API 仅适用于**华北2（北京）**地域。

## 两套 API 体系

### DashScope API

DashScope 原生接口分为两个版本：

- **[新版智能体应用 API](../../raw/_short/new-agent-application-api-reference-d745b325d97fcf2e.md)**：适用于 Agent 2.0 应用，支持深度思考、视觉理解、文件传入、记忆库和知识检索等高级功能。
- **[工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-81f0d3ecfd878b1f.md)**：适用于工作流应用和旧版智能体，支持 `messages` 多轮对话、工作流流式输出模式（`flow_stream_mode`）、自定义插件鉴权等。

**请求地址**：`POST https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion`

### Responses API（OpenAI 兼容）

基于 OpenAI Responses API 协议，可复用现有 OpenAI 代码库。分为同步和异步两种模式：

- **[同步调用](../../raw/application-api-reference/application-call/openai-responses-api/synchronous-call-api-reference.md)**：保持连接直到任务完成，适合实时交互。
- **[异步调用](../../raw/application-api-reference/application-call/openai-responses-api/asynchronous-call-api-reference.md)**：设置 `background=true`，立即返回任务 ID，通过轮询获取结果，适合耗时较长的任务。

**请求地址**：`POST https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses`

> **注意**：Responses API 目前不支持基于 `previous_response_id` 或 `conversation_id` 的自动上下文管理，需在每次请求中传递完整对话历史。如需云端会话管理（`session_id`），请使用 DashScope API。

## 关键参数速查

### DashScope API 核心参数

| 参数 | 类型 | 说明 | HTTP 位置 |
|------|------|------|-----------|
| `app_id` | string，必填 | 应用标识 | URL 路径 |
| `prompt` | string，必填 | 用户输入指令 | `input` 对象 |
| `session_id` | string，可选 | 云端对话历史标识，1小时无请求后失效 | `input` 对象 |
| `messages` | array，可选 | 多轮对话上下文（仅旧版/工作流），优先级高于 `session_id` | `input` 对象 |
| `workspace` | string，可选 | 子业务空间标识 | Header `X-DashScope-WorkSpace` |
| `stream` | boolean，默认 false | 流式输出，推荐开启 | Header `X-DashScope-SSE: enable` |
| `incremental_output` | boolean，默认 false | 增量输出，推荐开启 | `parameters` 对象 |
| `enable_thinking` | boolean，默认 false | 深度思考模式（仅新版智能体） | `parameters` 对象 |
| `has_thoughts` | boolean，默认 false | 输出思考过程 | `parameters` 对象 |
| `image_list` | array，可选 | 图片列表，支持 URL 和 Base64（仅新版智能体） | `input` 对象 |
| `file_list` | array，可选 | 文件 URL 列表（仅新版智能体） | `input` 对象 |
| `model_id` | string，可选 | 覆盖应用配置的模型（仅新版智能体） | `parameters` 对象 |
| `biz_params` | object，可选 | 自定义变量、插件参数、内置工具参数 | `input` 对象 |
| `flow_stream_mode` | string，可选 | 工作流流式模式（仅工作流） | `parameters` 对象 |

### Responses API 核心参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `input` | string / array，必填 | 文本字符串或消息数组，支持多模态（`input_text`、`input_image`、`input_file`） |
| `stream` | boolean，默认 false | 流式输出 |
| `background` | boolean，默认 false | 异步模式，返回任务 ID |

## 使用方式示例

### DashScope SDK（Python）单轮对话

```python
import os
from dashscope import Application

response = Application.call(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    app_id='YOUR_APP_ID',
    prompt='你是谁？'
)
print(response.output.text)
```

### Responses API（Python）同步调用

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/api/v2/apps/agent/YOUR_APP_ID/compatible-mode/v1/"
)
response = client.responses.create(input="你是谁？")
print(response.output[0].content[0].text)
```

### Responses API 异步调用流程

1. 创建任务：`client.responses.create(input="...", background=True)` → 获取 `task_id`
2. 轮询状态：`client.responses.retrieve(task_id)` → 检查 `status`
3. 终态处理：`completed` / `failed` / `cancelled`

## 限制和注意事项

- **地域限制**：所有应用调用 API 当前仅支持华北2（北京）地域。
- **异步不支持流式**：Responses API 异步模式（`background=true`）暂不支持 `stream=true`。
- **会话超时**：DashScope `session_id` 在连续 1 小时无请求后自动失效。
- **SDK 版本要求**：部分功能有最低版本要求，如 `messages` 需 Python SDK ≥ 2.0.1、Java SDK ≥ 2.17.0；`enable_thinking` 需 Java SDK ≥ 2.20.0；`flow_stream_mode` 需 Java SDK ≥ 2.22.23。
- **工作流流式输出**：推荐使用 `message_format_plus` 或 `message_format` 模式，`full_thoughts` 不推荐新业务使用。工作流应用需在控制台结束节点或流程输出节点开启流式输出开关并重新发布。
- **自定义变量上限**：提示词变量和插件各最多 10 个，变量名不可重复。
- **权限要求**：查询所有业务空间 ID 需主账号或具备 `AliyunBailianFullAccess` 权限的 RAM 子账号。

## 来源文档

- [应用调用](../../raw/application-api-reference/application-call.md) · [官网](https://help.aliyun.com/zh/model-studio/application-call)
- [获取APP ID和Workspace ID](../../raw/application-api-reference/application-call/obtain-the-app-id-and-workspace-id.md) · [官网](https://help.aliyun.com/zh/model-studio/obtain-the-app-id-and-workspace-id)
- [新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-d745b325d97fcf2e.md) · [官网](https://help.aliyun.com/zh/model-studio/new-agent-application-api-reference)
- [DashScope API](../../raw/application-api-reference/application-call/application-dashscope-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-dashscope-api-reference)
- [工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-81f0d3ecfd878b1f.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-and-workflow-application-api-reference)
- [Responses API](../../raw/application-api-reference/application-call/openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-responses-api)
- [异步调用API参考](../../raw/application-api-reference/application-call/openai-responses-api/asynchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/asynchronous-call-api-reference)
- [同步调用 API 参考](../../raw/application-api-reference/application-call/openai-responses-api/synchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/synchronous-call-api-reference)


