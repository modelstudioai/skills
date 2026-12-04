# application call

百炼平台支持通过 API 调用已发布的智能体应用和工作流应用，提供 DashScope 原生接口和 OpenAI 兼容的 Responses API 两种接入方式。开发者可根据场景选择同步或异步调用模式，实现单轮对话、多轮对话、[流式输出](../concepts/streaming-output.md)及多模态输入等功能。本文汇总应用调用的核心参数、使用方式和注意事项。

## 前置准备

调用任何应用前，需完成以下步骤：

1. **创建并发布应用**：在[应用管理](https://bailian.console.aliyun.com/?tab=app#/app-center)页面创建智能体或工作流应用，获取 `APP_ID`。
2. **获取 API Key**：通过密钥管理页面获取，建议配置到环境变量 `DASHSCOPE_API_KEY`。
3. **获取 Workspace ID（按需）**：若应用位于子业务空间，还需提供 `Workspace ID`。详见 [获取APP ID和Workspace ID](../../raw/application-api-reference/application-call/obtain-the-app-id-and-workspace-id.md)。
4. **安装 SDK（可选）**：DashScope 方式需安装 DashScope SDK；Responses API 方式需安装 OpenAI SDK。

> **注意**：当前所有应用调用 API 仅适用于**华北2（北京）地域**。

## 两套 API 体系

### DashScope API

DashScope 原生接口分为两个版本：

| 接口 | 适用对象 | 参考文档 |
|------|---------|---------|
| 新版智能体应用 API | Agent 2.0 智能体 | [新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-d745b325d97fcf2e.md) |
| 工作流与旧版智能体应用 API | 工作流应用、旧版智能体 | [工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-81f0d3ecfd878b1f.md) |

**请求地址**：`POST https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion`

### Responses API（OpenAI 兼容）

基于 OpenAI Responses API 协议，可复用现有 OpenAI 代码库，支持同步和异步两种模式。详见 [同步调用 API 参考](../../raw/application-api-reference/application-call/openai-responses-api/synchronous-call-api-reference.md) 和 [异步调用API参考](../../raw/application-api-reference/application-call/openai-responses-api/asynchronous-call-api-reference.md)。

**请求地址**：`POST https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses`

**SDK base_url**：`https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/`

## 关键参数

### DashScope API 通用参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `app_id` | string | 是 | 应用标识，HTTP 调用时放入 URL |
| `prompt` | string | 是 | 用户输入指令，HTTP 调用时放入 `input` 对象 |
| `session_id` | string | 否 | 云端对话历史标识，连续 1 小时无请求后失效 |
| `messages` | array | 否 | 自定义多轮对话上下文（仅工作流/旧版智能体），传入后忽略 `session_id` 和 `prompt` |
| `workspace` | string | 否 | 子业务空间 ID，HTTP 调用时通过 Header `X-DashScope-WorkSpace` 传递 |
| `stream` | boolean | 否 | 是否[流式输出](../concepts/streaming-output.md)，默认 `false`，推荐设为 `true` |
| `incremental_output` | boolean | 否 | 流式模式下是否增量输出，默认 `false`，推荐设为 `true` |
| `biz_params` | object | 否 | 自定义变量和插件参数 |

### 新版智能体专有参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `enable_thinking` | boolean | 启用深度思考模式，需配合 `has_thoughts=true` 获取思考过程 |
| `has_thoughts` | boolean | 是否输出思考过程到 `thoughts` 字段 |
| `image_list` | array | 图片列表，支持 URL 和 Base64 Data URL，需应用内选择视觉理解模型 |
| `file_list` | array | 文件 URL 列表 |
| `model_id` | string | 覆盖应用配置的模型，API 传值优先于控制台配置 |

### 工作流专有参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `flow_stream_mode` | string | 工作流[流式输出](../concepts/streaming-output.md)模式：`message_format_plus`（推荐，全节点推送）、`message_format`（指定节点输出）、`full_thoughts`（默认，不推荐新业务使用） |

### Responses API 参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `input` | string/array | 是 | 简单字符串或消息数组，支持多模态（`input_text`、`input_image`、`input_file`） |
| `stream` | boolean | 否 | 是否流式输出，默认 `false` |
| `background` | boolean | 否 | 是否异步执行，默认 `false`；设为 `true` 立即返回任务 ID |

> **注意**：Responses API 目前不支持基于 `pre_response_id` 或 `conversation_id` 的自动上下文管理，需在每次请求中传递完整对话历史。DashScope API 则可通过 `session_id` 自动携带云端对话历史。

## 使用方式

### DashScope 单轮调用示例（Python）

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

### Responses API 同步调用示例（Python）

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=f'https://dashscope.aliyuncs.com/api/v2/apps/agent/YOUR_APP_ID/compatible-mode/v1/'
)
response = client.responses.create(input="你是谁？")
print(response.model_dump_json(indent=2))
```

### Responses API 异步调用流程

1. 设置 `background=True` 创建任务，获取任务 ID
2. 轮询 `client.responses.retrieve(task_id)` 查询状态
3. 状态变为 `completed`/`failed`/`cancelled` 时获取最终结果

```python
response = await client.responses.create(
    input="生成一份分析报告",
    background=True
)
task_id = response.id
# 轮询直到终态
result = await client.responses.retrieve(task_id)
```

### 流式输出

- **DashScope HTTP**：Header 中设置 `X-DashScope-SSE: enable`
- **DashScope Java SDK**：使用 `streamCall` 接口
- **Responses API**：设置 `stream=True`，遍历 chunk 中的 `delta` 字段

工作流应用使用流式输出时，需在控制台结束节点或流程输出节点中启用流式输出开关并重新发布。

## 限制和注意事项

- **地域限制**：所有应用调用 API 当前仅支持华北2（北京）地域。
- **session_id 有效期**：连续 1 小时无请求后自动失效。
- **异步不支持流式**：Responses API 的异步模式（`background=true`）暂不支持 `stream=true`。
- **自定义变量上限**：每个应用的提示词变量不超过 10 个，插件不超过 10 个。
- **SDK 版本要求**：部分功能有最低版本要求，如 `enable_thinking` 需 Java SDK ≥ 2.20.0，`file_list` 需 Python SDK ≥ 2.0.1 / Java SDK ≥ 2.21.13，`flow_stream_mode` 需 Java SDK ≥ 2.22.23。
- **工作流嵌套限制**：`message_format_plus` 模式下，循环/批处理节点的子画布内不能再嵌套循环或批处理节点。
- **Workspace ID 权限**：RAM 子账号查看业务空间管理页面需具备超级管理员角色或 `AliyunBailianFullAccess` 权限。

> **注意**：`flow_stream_mode` 的默认值 `full_thoughts` 已不推荐新业务使用，建议迁移至 `message_format` 或 `message_format_plus`。

## 来源文档

- [应用调用](../../raw/application-api-reference/application-call.md) · [官网](https://help.aliyun.com/zh/model-studio/application-call)
- [获取APP ID和Workspace ID](../../raw/application-api-reference/application-call/obtain-the-app-id-and-workspace-id.md) · [官网](https://help.aliyun.com/zh/model-studio/obtain-the-app-id-and-workspace-id)
- [DashScope API](../../raw/application-api-reference/application-call/application-dashscope-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-dashscope-api-reference)
- [新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-d745b325d97fcf2e.md) · [官网](https://help.aliyun.com/zh/model-studio/new-agent-application-api-reference)
- [工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-81f0d3ecfd878b1f.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-and-workflow-application-api-reference)
- [Responses API](../../raw/application-api-reference/application-call/openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-responses-api)
- [同步调用 API 参考](../../raw/application-api-reference/application-call/openai-responses-api/synchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/synchronous-call-api-reference)
- [异步调用API参考](../../raw/application-api-reference/application-call/openai-responses-api/asynchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/asynchronous-call-api-reference)


