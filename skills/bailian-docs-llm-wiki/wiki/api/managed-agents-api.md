# managed agents api

Managed Agents API 是阿里云百炼提供的智能体托管运行时，由平台负责会话管理、沙箱环境、工具执行与事件流推送。开发者通过 REST 接口或 DashScope SDK（Python / Java）创建 Agent、Environment 和 Session，提交任务后以 SSE 方式异步接收执行结果。本文汇总接入前提、Endpoint 约定、关键参数、调用流程与错误处理要点。

## 功能与资源模型

API 按资源划分为多个模块，完整清单见 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md)：

| 模块 | 用途 |
| --- | --- |
| Agent | 定义智能体（名称、模型、系统提示词），通常创建一次长期复用 |
| Environment | 运行沙箱环境（`config.type=cloud`），支持 `apt` / `pip` / `npm` 预装包 |
| Session and Event | 会话生命周期与事件收发，同一 Session 支持多轮交互并保留上下文 |
| Dynamic Workflow | 动态工作流编排 |
| File / Memory Store / Skill | 文件、记忆存储、技能管理 |
| Vault / Credential | 密钥与凭据托管 |
| Deployment / Webhook / Usage | 部署、回调通知与用量查询 |

模型在创建 Agent 时通过 `model` 字段指定，官方示例使用 `qwen-plus`；具体可选模型列表以控制台与 Agent 接口文档为准。

## 接入前提与认证

1. 开通阿里云百炼，在控制台 **API Key** 页面创建 Key（形如 `sk-xxx`）。
2. 获取工作空间 ID：控制台右上角下拉菜单查看，形如 `ws_xxxxxxxxxxxx`。
3. 全部请求通过 HTTP Header 携带 API Key，一个 Key 可访问其归属工作空间下的全部资源：

```text
Authorization: Bearer <your-api-key>
```

权限方面，阿里云主账号可直接调用所有接口，RAM 子账号需先获得授权，Key 的权限范围由控制台配置。详见 [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md)。

> **注意**：API Key 具有账号级权限，不要写入公开仓库或在公开渠道分享。建议导出为环境变量 `DASHSCOPE_API_KEY` 使用。

## Endpoint 与请求约定

基地址按工作空间与地域拼装（见 [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md)）：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio
```

- `region` 当前仅支持 `cn-beijing`。
- 请求体为 JSON，需设置 `Content-Type: application/json`。
- 每次响应携带 `x-request-id` 头，用于问题定位。

### 分页参数

| 参数 | 说明 |
| --- | --- |
| `limit` | 默认 20，最大 100 |
| `page` | 首次不传，后续传上一次响应的 `next_page`；响应不含 `next_page` 表示末页 |

> **注意**：会话资源列表是例外，`limit` 取值 1～1000、默认 100，与其他列表端点的上限不一致，编写通用分页逻辑时需单独处理。

## SDK 版本要求

| 能力 | Python SDK | Java SDK |
| --- | --- | --- |
| Managed Agents 基础模块 | ≥ 1.26.2 | ≥ 2.22.24 |
| 会话级 Agent 配置覆盖（`agent` 对象与 patch）、会话级 MCP 请求头（`mcp_configs`） | ≥ 1.27.7 | ≥ 2.23.2 |

直接调用 REST 接口不受上述版本限制。安装方式：`pip install dashscope`，或引入 Maven 依赖 `com.alibaba:dashscope-sdk-java`。Java 示例使用 `Map.of`，需要 JDK 9 及以上。

> **注意**：[快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md) 中的示例固定使用 Python 1.27.7 / Java 2.23.2，而概览页给出的最低版本为 1.26.2 / 2.22.24。若照抄示例中的会话级覆盖写法，请按示例版本安装，否则低版本 SDK 会缺少对应参数。

## 典型调用流程

1. **创建 Agent**：`POST /agents`，传入 `name`、`model`、系统提示词，返回 `agent_xxx`。
2. **创建 Environment**：`POST /environments`，传入 `name` 与 `config.type=cloud`，返回 `env_xxx`。
3. **创建 Session**：`POST /sessions`，绑定 `agent={"type":"agent","id":AGENT_ID}` 与 `environment_id`，返回 `sesn_xxx`。业务侧需保存会话与 Session ID 的映射。
4. **建立 SSE 连接**：`GET /sessions/{id}/events/stream`，携带 `Accept: text/event-stream`，确认 HTTP 2xx 且 `Content-Type` 为 `text/event-stream` 后再继续。
5. **提交任务**：`POST /sessions/{id}/events`，`input` 中包含用户 `message` 与 `text` 内容块。HTTP 200 仅表示输入已入队，结果通过 SSE 返回，不在 POST 响应体中。

### 系统提示词字段命名差异

| 调用方式 | 字段名 |
| --- | --- |
| REST | `system` |
| Python SDK | `system_prompt` |
| Java SDK | `systemPrompt` |

### 判断本轮是否结束

依据 `session_status` 事件的 `content[].data.session_status` 与 `content[].data.stop_reason`（Python 对应可空字符串 `event.session_status` 与可空字典 `event.stop_reason`）：

| Session 状态 | 停止原因 | 含义与后续动作 |
| --- | --- | --- |
| `running` | `null` | 继续接收事件 |
| `idle` | `null` | 新建会话可能即为空闲，不能据此认定任务已完成 |
| `idle` | `end_turn` | 本轮正常完成，可复用同一 Session 发起下一轮 |
| `idle` | `requires_action` | 等待工具审批，需处理审批或中断本轮，不是执行成功 |
| `idle` | `retries_exhausted` | 重试耗尽，本轮失败，发起下一轮前先查看错误 |
| `terminated` | 不解读 | 会话已终止，不能继续 |

> **注意**：Message 顶层的 `status=completed` 表示消息完整性，不代表 Session 状态，不要用它判断任务结束。

## 错误处理

业务错误响应结构如下，`request_id` 与响应头 `x-request-id` 一致：

```json
{
  "type": "error",
  "error": { "code": "AGENT_001", "message": "智能体不存在" },
  "request_id": "35feaacc-7914-948f-a38e-010bf8095bc1"
}
```

常见错误码（完整说明见 [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md)）：

| code | HTTP | 说明 |
| --- | --- | --- |
| `AGENT_001` | 404 | 智能体不存在 |
| `400` | 400 | 参数校验失败，`message` 给出具体原因 |
| `InvalidApiKey` | 401 | 未携带或 API Key 无效（网关层） |
| `Endpoint.AccessDenied` | 403 | 工作空间不存在或无权限（网关层） |
| `BadRequest.IllegalEndpoint` | 400 | 工作空间路由无效（网关层） |

HTTP 状态码语义：400 参数问题、401 Key 无效、403 工作空间无权限、404 资源不存在、409 当前资源状态不允许该操作、429 请求过于频繁、500 服务内部异常。

> **注意**：网关层错误（鉴权、工作空间路由）返回扁平结构 `{"request_id", "code", "message"}`，业务错误才是嵌套的 `error.code`。客户端解析错误时需兼容两种结构，否则会漏掉 401/403 类失败原因。

## 限制与注意事项

- **地域限制**：Endpoint 目前仅支持 `cn-beijing`，跨地域调用会返回路由类错误。
- **环境预热**：Environment 追加 `apt` / `pip` / `npm` 包后安装可能耗时数分钟以上；预热未完成时创建 Session 会被拒绝，返回 `invalid_parameter`，提示 `The environment is still being prepared...`。需轮询环境就绪后再建会话。
- **SSE 不回放历史**：流只推送实时事件，必须先确认连接就绪再提交任务，否则可能丢失早期事件。断线重连需自行补齐历史事件。
- **SDK 连接时序差异**：Python SDK 1.27.7 的 `stream()` 在返回前同步打开 HTTP 流，可先进入流上下文再 `send()`；Java SDK 2.23.2 的 `AgentStudioEventStream` 异步建连且无公开的就绪等待接口，官方示例改用 `HttpURLConnection` 接收 SSE、校验响应头后再通过 SDK 发送任务。
- **包路径**：Java 的 `Message`、`ClientEvents` 位于 `.message` 包，流类位于 `.resource`，不在 `.model` 包中。
- **超时不等于失败**：客户端墙钟超时（如示例中的 120 秒）后结果应视为未知，先查询 Session 状态与事件历史，不要自动重发任务。
- **Ctrl+C 只关闭订阅**，不会终止 Session；回到 `idle` 也不会删除会话，Session 可继续复用。

## 来源文档

- [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-authentication)
- [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-overview)
- [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api)
- [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quickstart)
- [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-errors)


