# application call

百炼应用（智能体、工作流）在控制台创建并发布后，可通过 API 集成到业务系统中。平台提供两套调用协议：原生 **DashScope API**（功能最全）与 **OpenAI 兼容的 Responses API**（便于复用 OpenAI 生态代码，支持同步/异步）。本文汇总两套协议的端点、关键参数、多轮对话与流式输出方式，以及地域、版本等限制。

## 调用方式总览

| 协议 | 适用应用 | 端点 | 参考文档 |
| --- | --- | --- | --- |
| DashScope | 新版智能体（Agent 2.0） | `POST /api/v1/apps/{APP_ID}/completion` | [新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-d745b325d97fcf2e.md) |
| DashScope | 工作流、旧版智能体 | `POST /api/v1/apps/{APP_ID}/completion` | [工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-81f0d3ecfd878b1f.md) |
| Responses（同步） | 智能体、工作流 | `POST /api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses` | [同步调用 API 参考](../../raw/application-api-reference/application-call/openai-responses-api/synchronous-call-api-reference.md) |
| Responses（异步） | 智能体、工作流 | 同上，请求体 `background=true` | [异步调用API参考](../../raw/application-api-reference/application-call/openai-responses-api/asynchronous-call-api-reference.md) |

域名均为 `https://dashscope.aliyuncs.com`。协议入口索引见 [应用调用](../../raw/application-api-reference/application-call.md) 与 [DashScope API](../../raw/application-api-reference/application-call/application-dashscope-api-reference.md)。

> **注意**：上述四篇 API 文档均标注"仅适用于华北2（北京）地域"，而 [获取APP ID和Workspace ID](../../raw/application-api-reference/application-call/obtain-the-app-id-and-workspace-id.md) 中提到法兰克福、新加坡、东京等地域的 Base URL 需携带 Workspace ID——那是**模型调用**的地域规则，不能据此推断应用调用已支持这些地域。

## 前置准备

1. **创建并发布应用**：在控制台「应用管理」创建智能体或工作流应用；修改提示词变量、插件、节点流式开关后必须**重新发布**才对 API 生效。
2. **获取 APP ID**：应用管理页面的应用卡片上复制。
3. **获取 API Key**：密钥管理页面获取，建议配置到环境变量 `DASHSCOPE_API_KEY`，不要硬编码。
4. **Workspace ID（条件必需）**：
   - 应用在**默认业务空间**：只需 APP ID。
   - 应用在**子业务空间**：需额外传 Workspace ID。DashScope 走 Header `X-DashScope-WorkSpace`，SDK 走 `workspace` 参数。
   - 获取途径：控制台右上角业务空间弹窗（当前空间）、业务空间管理页（需主账号或 `AliyunBailianFullAccess`/`AliyunBailianControlFullAccess` 权限）、`bl workspace list`（百炼 CLI）、ModelStudio `ListWorkspaces` OpenAPI。详见 [获取APP ID和Workspace ID](../../raw/application-api-reference/application-call/obtain-the-app-id-and-workspace-id.md)。
5. **安装 SDK（可选）**：DashScope Python/Java SDK 或 OpenAI SDK。
6. **在线调试**：应用卡片 → 发布 → API 调试。

## DashScope API

### 关键请求参数

| 参数 | 类型 | 说明 | HTTP 位置 |
| --- | --- | --- | --- |
| `app_id` | string | 必填，应用标识 | URL 路径 |
| `prompt` | string | 用户输入指令 | `input` |
| `session_id` | string | 云端对话历史标识，**连续 1 小时无请求后失效**；使用时必须传 `prompt` | `input` |
| `messages` | array | 自管理上下文（system/user/assistant），仅工作流与旧版智能体文档列出 | `input` |
| `workspace` | string | 子业务空间标识 | Header `X-DashScope-WorkSpace` |
| `stream` | boolean | 默认 `false`，推荐 `true` 降低超时风险 | Header `X-DashScope-SSE: enable` |
| `incremental_output` | boolean | 默认 `false`（全量重发），推荐 `true`（增量 delta） | `parameters` |
| `flow_stream_mode` | string | 工作流流式模式，默认 `full_thoughts` | `parameters` |
| `enable_thinking` | boolean | 思考模式开关（新版智能体） | `parameters` |
| `has_thoughts` | boolean | 是否输出 `thoughts` 字段 | `parameters` |
| `image_list` | array | 图片 URL 或 Data URL（Base64），需应用选用视觉理解模型 | `input` |
| `file_list` | array | 文件 URL 列表 | `input` |
| `model_id` | string | 覆盖应用内配置的模型 | `parameters` |
| `biz_params` | object | 自定义变量/插件/内置工具参数 | `input` |

Java SDK 对应驼峰命名（`appId`、`setSessionId`、`incrementalOutput`、`enableThinking`、`hasThoughts`、`modelId`、`bizParams`），流式调用使用 `streamCall`。

### 多轮对话

- **托管历史**：传 `session_id` + `prompt`，服务端自动拼接云端历史。
- **自管理历史**：传 `messages`，无需 `prompt`/`session_id`。
- **优先级**：同时传 `session_id` 与 `messages` 时，模型只使用 `messages`，忽略 `session_id` 和 `prompt`。

### 工作流流式模式（`flow_stream_mode`）

| 取值 | 输出字段 | 说明 |
| --- | --- | --- |
| `message_format_plus`（推荐） | `workflow_message` | 覆盖全部节点类型；文本类节点 `message.content` 为增量需拼接，JSON 类节点为完整快照需整体替换；`node_is_completed=true` 表示节点结束；子画布节点通过 `parent_node_id` 标识父节点 |
| `message_format`（推荐） | `message` | 仅输出流程输出/结束节点结果，需在控制台开启该节点的流式输出开关 |
| `full_thoughts`（默认） | `thoughts` | 不推荐新业务使用，必须同时设置 `has_thoughts=true` |

> **注意**：`message_format_plus` 暂不支持嵌套子画布——循环/批处理节点的子画布内不能再放循环或批处理节点。默认值 `full_thoughts` 已被标注为不推荐，新接入请直接使用 `message_format` 或 `message_format_plus`。

### 自定义参数 `biz_params`

- **工作流**：开始节点的自定义变量直接平铺，如 `biz_params = {"city": "杭州"}`。
- **智能体**：
  - `user_prompt_params`：提示词变量，变量名不可重复，上限 10 个。
  - `user_defined_params`：键为插件 `TOOL_ID` 或内置工具名，值为参数对象；插件不可重复，上限 10 个。
  - `user_defined_tokens`：插件的用户级鉴权信息。
- **新版智能体内置工具**：
  - `builtin_tools_agentstudio_memory.memory_stores`：按记忆库覆盖 `entity_id`（4~64 字符），每个 `memory_store_id` 只能出现一次，未列出的沿用应用配置。
  - `builtin_tools_search_knowledgebases.kb_search_configs`：按知识库设置 `search_filters`（按标签过滤时 `tags` 用数组），传入时必须为非空数组，每个 `id` 只能出现一次。

### 思考模式与多模态

- `enable_thinking=true` 时模型先输出思考过程；**必须同时设置 `has_thoughts=true`** 才能在 `thoughts`/`thought` 字段拿到思考内容，最终答案在 `text`。
- 未传 `enable_thinking` 时以应用内模型开关为准；传了则以 API 为准。`model_id` 同理，API 优先于控制台配置。
- 开启思考模式仍有极小概率不返回思考过程，客户端需容错。

### SDK 最低版本

| 能力 | Python | Java |
| --- | --- | --- |
| 基础调用 | — | ≥ 2.12.0 |
| `messages` / `file_list` / `flow_stream_mode` | ≥ 2.0.1 | ≥ 2.17.0 / 2.21.13 / 2.22.23 |
| `model_id` | — | ≥ 2.19.3 |
| `enable_thinking` | — | ≥ 2.20.0 |

## Responses API（OpenAI 兼容）

`base_url`：`https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1`

### 同步调用

- `input`：字符串（单轮）或消息数组（多轮/多模态）。
- 多模态 `content` 数组元素类型：`input_text`（`text`）、`input_image`（`image_url`）、`input_file`（`file_url`，**仅智能体应用支持文件**）。
- `stream=true` 开启流式，遍历 chunk 读取 `delta`；工作流应用需在结束节点或流程输出节点开启流式输出并重新发布。

```python
from openai import OpenAI
import os

app_id = 'APP_ID'
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=f'https://dashscope.aliyuncs.com/api/v2/apps/agent/{app_id}/compatible-mode/v1/'
)
resp = client.responses.create(input="你是谁？")
print(resp.model_dump_json(indent=2))
```

> **注意**：基于 `pre_response_id` / `conversation_id` 的上下文能力尚未支持，当前每次请求必须传完整对话历史；不要按 OpenAI 官方的会话续接语义编写代码。

### 异步调用

适合报告生成、多步骤工具调用等长耗时任务，避免连接超时。

1. `responses.create(..., background=True)` → 立即返回任务 ID。
2. 轮询 `responses.retrieve(task_id)` 查询 `status`。
3. 终态为 `completed` / `failed` / `cancelled` 时退出轮询；成功时结果在 `output[0].content[0].text`。

支持创建、查询、取消、删除任务，Python（`AsyncOpenAI`）与 Java（OpenAI SDK）均有示例，参见 [异步调用API参考](../../raw/application-api-reference/application-call/openai-responses-api/asynchronous-call-api-reference.md)。

> **注意**：异步任务不支持 `stream=true`，`background` 与流式输出互斥。

## 限制与注意事项

- **地域**：应用调用 API 目前仅支持华北2（北京）。
- **协议选型**：需要 `session_id` 托管历史、思考过程、工作流细粒度节点流、记忆库/知识库覆盖等能力时用 DashScope；需要复用 OpenAI SDK/生态或异步任务时用 Responses API。
- **发布生效**：变量、插件、节点流式开关等控制台变更必须重新发布应用。
- **会话过期**：`session_id` 空闲 1 小时后失效，长会话需自行兜底重建。
- **权限**：RAM 子账号默认只能查看已加入业务空间的 ID；访问业务空间管理页需超级管理员角色，OpenAPI `ListWorkspaces` 的 RAM 策略与控制台角色相互独立。
- **安全**：API Key 通过环境变量注入，避免硬编码进代码仓库。
- **流式拼接**：`incremental_output=false` 时每次返回全量序列，直接追加会重复；工作流 `message_format_plus` 下文本节点与 JSON 节点的拼接策略不同，需分别处理。

## 来源文档

- [应用调用](../../raw/application-api-reference/application-call.md) · [官网](https://help.aliyun.com/zh/model-studio/application-call)
- [获取APP ID和Workspace ID](../../raw/application-api-reference/application-call/obtain-the-app-id-and-workspace-id.md) · [官网](https://help.aliyun.com/zh/model-studio/obtain-the-app-id-and-workspace-id)
- [DashScope API](../../raw/application-api-reference/application-call/application-dashscope-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-dashscope-api-reference)
- [新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-d745b325d97fcf2e.md) · [官网](https://help.aliyun.com/zh/model-studio/new-agent-application-api-reference)
- [工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-81f0d3ecfd878b1f.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-and-workflow-application-api-reference)
- [Responses API](../../raw/application-api-reference/application-call/openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-responses-api)
- [同步调用 API 参考](../../raw/application-api-reference/application-call/openai-responses-api/synchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/synchronous-call-api-reference)
- [异步调用API参考](../../raw/application-api-reference/application-call/openai-responses-api/asynchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/asynchronous-call-api-reference)


