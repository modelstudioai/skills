# managed agents api

Managed Agents API 是阿里云百炼提供的智能体托管运行时，平台负责会话管理、沙箱环境、工具执行与事件流推送。开发者通过 REST 接口或 DashScope SDK（Python / Java）创建 Agent、绑定运行环境、开启 Session 并以 SSE 方式接收执行结果。完整接口清单见 [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md)。

## 核心资源与功能

| 资源 | 说明 |
| --- | --- |
| **Agent** | 定义模型、系统提示词与技能配置；支持版本管理与归档 |
| **Environment** | 云端沙箱运行环境（`config.type=cloud`），可预装 apt/pip/npm 包 |
| **Session & Event** | 多轮会话容器，通过 Event 投递用户消息或工具回执，SSE 实时推送执行过程 |
| **Dynamic Workflow** | 动态工作流的创建、发布与版本管理 |
| **File** | multipart/form-data 上传文件，运行时挂载到 Session |
| **Memory Store** | 持久化记忆存储，支持版本历史与正文擦除 |
| **Skill** | 可复用的技能包，支持多版本上传与下载 |
| **Vault & Credential** | 密钥保险库与凭据管理 |
| **Webhook** | 事件回调端点，支持启用/禁用、签名密钥重置与测试 |
| **Usage** | 按工作空间、Agent 或 Session 维度查询用量汇总与趋势 |

## Endpoint 与认证

### Endpoint

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio
```

- `workspace_id`：控制台右上角获取，形如 `ws_xxxxxxxxxxxx`
- `region`：当前仅支持 `cn-beijing`

### 认证

所有请求通过 HTTP Header 携带 API Key，详见 [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md)：

```text
Authorization: Bearer <your-api-key>
```

API Key 在[百炼控制台](https://bailian.console.aliyun.com/?tab=model#/api-key)创建，一个 Key 可访问其归属工作空间下的全部资源。RAM 子账号需获得相应权限授权后方可调用。

> **注意**：API Key 具有账号级权限，不要提交到代码仓库或在公开渠道分享。建议配置为环境变量 `DASHSCOPE_API_KEY`。

## SDK 版本要求

| 能力 | Python SDK 最低版本 | Java SDK 最低版本 |
| --- | --- | --- |
| Managed Agents 基础功能 | v1.26.2 | v2.22.24 |
| 会话级智能体配置覆盖（`agent` 对象与 patch）、会话级 MCP 请求头（`mcp_configs`） | v1.27.7 | v2.23.2 |

直接调用 REST 接口不受 SDK 版本限制。安装命令：

```bash
pip install dashscope>=1.27.7
```

```xml
<dependency>
    <groupId>com.alibaba</groupId>
    <artifactId>dashscope-sdk-java</artifactId>
    <version>2.23.2</version>
</dependency>
```

## 关键参数与约定

### 请求与响应

- 请求体为 JSON，`Content-Type: application/json`（File 上传除外，使用 `multipart/form-data`）。
- 每次响应携带 `x-request-id` 头，可用于问题排查。

### 分页

列表端点统一支持分页参数：

| 参数 | 默认值 | 取值范围 | 说明 |
| --- | --- | --- | --- |
| `limit` | 20 | 1–100 | 每页条数 |
| `page` | 不传（首页） | 上一次响应的 `next_page` | 翻页令牌 |

响应不含 `next_page` 表示已是末页。

> **注意**：Session 列表的分页规则与其他资源不同——`limit` 取值 1–1000，默认 100。使用时请留意区分。

### Session 状态判断

通过 SSE 接收的 `session_status` 事件中 `session_status` 与 `stop_reason` 组合判断执行结果：

| session_status | stop_reason | 含义 |
| --- | --- | --- |
| `running` | `null` | 执行中，继续接收事件 |
| `idle` | `end_turn` | 本轮正常完成，可发起下一轮 |
| `idle` | `requires_action` | 等待工具审批，需处理审批或中断 |
| `idle` | `retries_exhausted` | 重试耗尽，本轮失败 |
| `idle` | `null` | 新建会话的空闲态，不代表任务已完成 |
| `terminated` | — | 会话已终止，不可继续 |

Message 顶层的 `status=completed` 表示消息完整性，**不是** Session 状态，不要混淆。

## 使用方式：端到端流程

完整的五分钟上手示例见 [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md)，核心步骤如下：

1. **创建 Agent** — `POST /agents`，指定 `name`、`model`（如 `qwen-plus`）和系统提示词。Agent 通常只创建一次并长期复用。
2. **创建 Environment** — `POST /environments`，`config.type=cloud`。若配置了预装包，需等待预热完成后再创建 Session。
3. **创建 Session** — `POST /sessions`，绑定 Agent ID 和 Environment ID。同一 Session 支持多轮交互并保留上下文。
4. **建立 SSE 连接** — `GET /sessions/{id}/events/stream`，`Accept: text/event-stream`。**确认 HTTP 连接就绪后**再提交任务。SSE 推送实时事件，不回放历史。
5. **发送 Event** — `POST /sessions/{id}/events`，提交包含用户消息的 `input`。HTTP 200 表示输入已入队，执行结果通过 SSE 异步返回。

curl 最小示例（创建 Agent）：

```bash
curl -X POST "$AGENTSTUDIO_URL/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-agent",
    "model": {"id": "qwen-plus"},
    "system": "你是一位 Python 专家。"
  }'
```

## 错误处理

错误响应结构及常见错误码详见 [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md)。业务错误与网关错误的响应结构不同：

- **业务错误**：嵌套结构 `{"type": "error", "error": {"code": "...", "message": "..."}, "request_id": "..."}`
- **网关错误**（鉴权/路由类）：扁平结构 `{"request_id": "...", "code": "...", "message": "..."}`

常见 HTTP 状态码：

| 状态码 | 含义 |
| --- | --- |
| 400 | 参数缺失、格式错误或超出取值范围 |
| 401 | API Key 无效 |
| 403 | 工作空间无权限 |
| 404 | 资源不存在 |
| 409 | 当前资源状态不允许该操作 |
| 429 | 请求过于频繁 |
| 500 | 服务内部异常 |

排查问题时使用响应中的 `request_id`（与响应头 `x-request-id` 一致）定位具体请求。

## 限制与注意事项

- **地域限制**：当前仅支持 `cn-beijing`。
- **Environment 预热**：配置预装包后，安装可能需要数分钟甚至更长。预热未完成时创建 Session 会被拒绝（`invalid_parameter`）。
- **SSE 不回放历史**：断线重连后需自行补齐历史事件，参见客户端流式接收与恢复的最佳实践。
- **Java SDK 异步连接**：Java SDK 的 `AgentStudioEventStream` 异步建立连接，没有公开的连接就绪等待接口。快速开始示例中使用标准 `HttpURLConnection` 检查响应头后再通过 SDK 发送任务，以规避时序问题。
- **更新操作使用 POST**：Agent、Session 等资源的更新接口为 `POST /{resource}/{id}`（非 PUT），会自动生成新版本号。Webhook 更新例外，使用 `PUT`。

## 来源文档

- [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api)
- [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-errors)
- [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-authentication)
- [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quickstart)
- [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-overview)


