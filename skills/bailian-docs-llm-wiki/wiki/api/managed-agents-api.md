# managed agents api

Managed Agents API 是阿里云百炼提供的智能体托管运行时，由平台负责会话管理、沙箱执行、工具调用与事件流推送。开发者通过 REST 接口或 DashScope SDK（Python / Java）创建 Agent、绑定运行环境、开启 Session 并以 SSE 流式接收执行结果。本文汇总认证方式、Endpoint 规则、核心资源清单、关键参数与常见限制，便于快速接入。

## 前提条件与认证

调用前需完成以下准备：

1. 开通阿里云百炼，在控制台创建 API Key（形如 `sk-xxx`）。
2. 获取工作空间 ID（形如 `ws_xxxxxxxxxxxx`），可在控制台右上角下拉菜单查看。

API 采用 **API Key** 鉴权，所有请求通过 HTTP Header 携带：

```text
Authorization: Bearer <your-api-key>
```

一个 Key 可访问其归属工作空间下的全部资源。建议将 Key 配置为环境变量 `DASHSCOPE_API_KEY`，避免硬编码。权限方面，阿里云主账号可直接调用所有接口，RAM 子账号需获得相应授权。详见 [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md)。

> **注意**：API Key 具有账号级权限，请勿在公开渠道分享或提交到代码仓库。

## Endpoint 与地域

API 基地址按工作空间与地域拼装：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio
```

- `workspace_id`：工作空间 ID
- `region`：地域 ID，**当前仅支持 `cn-beijing`**

请求体为 JSON（`Content-Type: application/json`），文件上传使用 `multipart/form-data`。每次响应携带 `x-request-id` 头，可用于问题定位。完整说明见 [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md)。

## SDK 版本要求

| 能力 | Python SDK 最低版本 | Java SDK 最低版本 |
| --- | --- | --- |
| Managed Agents 基础模块 | v1.26.2 | v2.22.24 |
| 会话级智能体配置覆盖（`agent` 对象与 patch）、会话级 MCP 请求头（`mcp_configs`） | v1.27.7 | v2.23.2 |

直接调用 REST 接口不受上述 SDK 版本限制。安装命令：

```bash
pip install dashscope==1.27.7
```

```xml
<dependency>
    <groupId>com.alibaba</groupId>
    <artifactId>dashscope-sdk-java</artifactId>
    <version>2.23.2</version>
</dependency>
```

## 核心资源与可用 API

平台围绕以下资源组织接口，各资源的 CRUD 及扩展操作均挂载在 `/api/v1/agentstudio` 下：

| 资源 | 典型端点 | 用途 |
| --- | --- | --- |
| **Agent** | `POST /agents`、`GET /agents/{id}`、`POST /agents/{id}/archive` | 创建、查询、更新（自动生成新版本号）、归档智能体 |
| **Environment** | `POST /environments`、`DELETE /environments/{id}` | 管理运行沙箱环境（`config.type=cloud`） |
| **Session & Event** | `POST /sessions`、`POST /sessions/{id}/events`、`GET /sessions/{id}/events/stream` | 创建会话、投递用户消息/工具回执、SSE 流式订阅 |
| **Dynamic Workflow** | `POST /dynamic_workflows`、`GET /dynamic_workflows/{id}/versions` | 创建并发布动态工作流，支持版本管理 |
| **File** | `POST /files`（multipart）、`GET /files/{id}` | 上传与管理文件 |
| **Memory Store** | `POST /memory_stores`、`POST /memory_stores/{id}/memories` | 持久化记忆存储，支持版本历史与正文擦除 |
| **Skill** | `POST /skills`、`POST /skills/{id}/versions` | 技能包管理与版本发布 |
| **Vault & Credential** | `POST /vaults`、`POST /vaults/{id}/credentials` | 密钥保险箱与凭据管理 |
| **Webhook** | `POST /webhook_endpoints`、`POST /webhook_endpoints/{id}/test` | 事件回调注册、启禁用、签名密钥重置 |
| **Usage** | `POST /usage/summary`、`POST /usage/trend` | 用量汇总与趋势查询 |

完整端点清单参见 [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md) 和 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) 目录页。

## 关键参数

### 分页

列表端点统一支持分页：

- `limit`：每页条数，默认 20，最大 100。
- `page`：首次不传，后续传上一次响应的 `next_page`；响应不含 `next_page` 表示末页。

> **注意**：会话资源列表（`GET /sessions/{id}/resources`）的分页规则例外——`limit` 取值 1～1000，默认 100，与通用列表端点不同。

### Agent 创建参数

- `name`：智能体名称
- `model`：模型标识，REST 格式为 `{"id": "qwen-plus"}`，Python SDK 可直接传字符串 `"qwen-plus"`
- 系统提示词字段名因接入方式而异：REST 为 `system`，Python SDK 为 `system_prompt`，Java SDK 为 `systemPrompt`

### Session 状态判断

通过 SSE 事件中的 `session_status` 和 `stop_reason` 判断执行结果：

| session_status | stop_reason | 含义 |
| --- | --- | --- |
| `running` | `null` | 执行中，继续接收事件 |
| `idle` | `end_turn` | 本轮正常完成，可发起下一轮 |
| `idle` | `requires_action` | 等待工具审批，需处理审批或中断 |
| `idle` | `retries_exhausted` | 重试耗尽，本轮失败 |
| `idle` | `null` | 新建会话可能处于空闲，不能据此认定任务已完成 |
| `terminated` | — | 会话已终止，不可继续 |

> **注意**：Message 顶层的 `status=completed` 表示消息完整性，**不是** Session 状态，不要混淆。

## 使用方式：端到端流程

典型的调用链路分五步，详见 [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md)：

1. **创建 Agent** — `POST /agents`，指定模型与系统提示词，获得 `agent_xxx`。通常只创建一次并长期复用。
2. **创建 Environment** — `POST /environments`，`config.type=cloud`，获得 `env_xxx`。同样长期复用。
3. **创建 Session** — `POST /sessions`，绑定 Agent 与 Environment，获得 `sesn_xxx`。同一 Session 支持多轮交互并保留上下文。
4. **建立 SSE 连接** — `GET /sessions/{id}/events/stream`，设置 `Accept: text/event-stream`。**必须确认 HTTP 连接就绪后再提交任务**。SSE 推送实时事件，不回放历史。
5. **发送 Event** — `POST /sessions/{id}/events`，提交包含用户消息的 `input`。HTTP 200 仅表示输入已入队，执行结果通过 SSE 异步返回。

curl 最小示例（步骤 5）：

```bash
curl -fsS -X POST "$AGENTSTUDIO_URL/sessions/$SESSION_ID/events" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "input": [
      {"role": "user", "type": "message",
       "content": [{"type": "text", "text": "你的任务描述"}]}
    ]
  }'
```

## 错误处理

错误响应结构如下，`request_id` 与响应头 `x-request-id` 一致：

```json
{
  "type": "error",
  "error": {
    "code": "AGENT_001",
    "message": "智能体不存在"
  },
  "request_id": "35feaacc-..."
}
```

常见错误码：

| code | HTTP 状态码 | 说明 |
| --- | --- | --- |
| `AGENT_001` | 404 | 智能体不存在 |
| `400` | 400 | 参数校验失败，`message` 给出具体原因 |
| `InvalidApiKey` | 401 | API Key 无效或未携带 |
| `Endpoint.AccessDenied` | 403 | 工作空间不存在或无权限 |
| `BadRequest.IllegalEndpoint` | 400 | 工作空间路由无效 |

> **注意**：鉴权与工作空间路由类错误由网关直接返回，响应结构为扁平的 `{"request_id", "code", "message"}`，与业务错误的嵌套 `error` 结构不同，解析时需区分。

完整错误码与 HTTP 状态码说明见 [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md)。

## 限制与注意事项

- **地域限制**：当前仅支持 `cn-beijing`，其他地域不可用。
- **环境预热**：若 Environment 配置了预装包（`apt`/`pip`/`npm`），安装可能需要数分钟。预热完成前创建 Session 会被拒绝，返回 `invalid_parameter`。
- **SSE 不回放历史**：断线后重连只能收到新事件，历史补齐需调用 `GET /sessions/{id}/events` 列表接口。
- **Java SDK 异步连接**：Java SDK 的 `AgentStudioEventStream` 异步建立连接，没有公开的连接就绪等待接口。快速开始示例中使用标准 `HttpURLConnection` 先检查响应头再发送任务，以规避时序问题。
- **Ctrl+C 不终止 Session**：关闭 SSE 订阅只是断开当前连接，Session 本身仍然存活，可重新订阅。
- **更新即新版本**：`POST /agents/{id}` 更新 Agent 会自动生成新版本号，注意版本管理。

## 来源文档

- [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-authentication)
- [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-overview)
- [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api)
- [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-errors)
- [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quickstart)


