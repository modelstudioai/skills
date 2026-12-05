# managed agents api

Managed Agents API 是阿里云百炼提供的智能体托管运行时，由平台负责会话管理、沙箱执行、工具调用与事件流推送。开发者通过 REST 接口或 DashScope SDK（Python / Java）创建 Agent、绑定运行环境、开启 Session 并以 SSE 流式接收执行结果。本文汇总接入前提、Endpoint 规则、资源清单、关键参数与常见错误处理。

## 接入前提与认证

1. 开通阿里云百炼，在控制台 **API Key** 页面创建并复制 API Key（形如 `sk-xxx`）。
2. 获取工作空间 ID：控制台右上角下拉菜单查看，形如 `ws_xxxxxxxxxxxx`。
3. 所有请求通过 HTTP Header 携带 API Key，一个 Key 可访问其归属工作空间下的全部资源：

```text
Authorization: Bearer <your-api-key>
```

建议将 Key 配置为环境变量（如 `DASHSCOPE_API_KEY`），不要提交到代码仓库或公开渠道。权限方面：阿里云主账号可直接调用所有接口；RAM 子账号需先获得授权，Key 的权限范围由控制台配置。详见 [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md)。

## Endpoint 与请求约定

基地址按工作空间与地域拼装：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio
```

- `workspace_id`：工作空间 ID，例如 `ws_xxxxxxxxxxxx`
- `region`：地域 ID，**当前仅支持 `cn-beijing`**

请求与响应约定（见 [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md)）：

- 请求体为 JSON，`Content-Type: application/json`；文件上传使用 `multipart/form-data`。
- 每次响应携带 `x-request-id` 头，可用于定位具体请求。
- 列表端点分页：`limit` 默认 20、最大 100；`page` 首次不传，后续传上一次响应的 `next_page`，响应不含 `next_page` 表示末页。**会话资源列表例外**：`limit` 取值 1～1000，默认 100。

## SDK 版本要求

| 能力 | Python SDK | Java SDK |
| --- | --- | --- |
| Managed Agents 基础模块 | ≥ v1.26.2 | ≥ v2.22.24 |
| 会话级智能体配置覆盖（`agent` 对象与 patch）、会话级 MCP 请求头（`mcp_configs`） | ≥ v1.27.7 | ≥ v2.23.2 |

直接调用 REST 接口不受上述 SDK 版本限制。安装方式：`pip install dashscope`，或引入 Maven 依赖 `com.alibaba:dashscope-sdk-java`。

> **注意**：[快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md) 中的示例固定使用 Python SDK 1.27.7 / Java SDK 2.23.2，而概览页的安装命令未锁定版本。若已安装旧版本，请重新执行安装命令升级，否则会话级配置覆盖等特性不可用。

## 资源与可用 API

完整目录见 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md)，核心资源如下：

| 资源 | 主要端点 | 用途 |
| --- | --- | --- |
| Agent | `POST /agents`、`GET /agents/{agent_id}`、`GET /agents`、`POST /agents/{agent_id}`、`POST /agents/{agent_id}/archive` | 创建、查询、更新（自动生成新版本号）、归档智能体 |
| Dynamic Workflow | `/dynamic_workflows` 及 `/versions` 子路径 | 创建并发布动态工作流，查询最新或固定版本 |
| Environment | `/environments` CRUD + `/archive` | 管理运行环境（沙箱） |
| Session and Event | `/sessions` CRUD、`/events`、`/resources` | 会话生命周期、投递用户消息或工具回执、SSE 事件流、运行时挂载文件与 Git 凭据 |
| File | `POST /files`、`GET /files/{file_id}`、`GET /files`、`DELETE /files/{file_id}` | 文件上传与元数据管理 |
| Memory Store | `/memory_stores`、`/memories`、`/memory_versions` | 记忆存储、记忆文件与历史版本，支持擦除版本正文（redact） |
| Skill | `/skills`、`/skills/{skill_id}/versions` | 技能包上传、版本管理与下载 |
| Vault / Credential | `/vaults`、`/vaults/{vault_id}/credentials` | 凭据保险库与凭据条目管理 |
| Webhook | `/webhook_endpoints` 及 enable/disable/test/reset_secret/events | 事件回调订阅与签名密钥管理 |
| Usage | `POST /usage/summary`、`POST /usage/trend` | 按工作空间、Agent 或 Session 查询用量 |

> **注意**：目录页列出了 Deployment 资源，但概览页的「可用 API」表中未包含对应端点，两处清单不一致，接入前请以最新的接口文档为准。另外 Webhook 的更新操作使用 `PUT`，与其他资源的 `POST` 更新风格不同，实现客户端时需注意。

## 关键参数

**创建 Agent**（`POST /agents`）：

- `name`：Agent 名称
- `model`：REST 中为对象 `{"id": "qwen-plus"}`；Python SDK 传 `model="qwen-plus"`，Java 传 `.model("qwen-plus")`
- 系统提示词字段名因接入方式而异：REST 为 `system`，Python 为 `system_prompt`，Java 为 `systemPrompt`

**创建 Environment**（`POST /environments`）：`name` + `config.type=cloud`。可选追加 `apt`、`pip`、`npm` 预装包。

**创建 Session**（`POST /sessions`）：

- `agent`：`{"type": "agent", "id": "<agent_id>"}`
- `environment_id`：绑定的环境 ID

**发送 Event**（`POST /sessions/{id}/events`）：`input` 数组，元素为 `{"role": "user", "type": "message", "content": [{"type": "text", "text": "..."}]}`。HTTP 200 仅表示输入已入队，执行异步进入 `running`，结果通过 SSE 返回，不在 POST 响应中。

## 典型调用流程

按 [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md) 的五步链路：

1. **创建 Agent**：指定 `name`、`model` 与系统提示词，得到 `agent_xxx`。通常只创建一次并长期复用。
2. **创建 Environment**：`config.type=cloud`，得到 `env_xxx`，同样长期复用。
3. **创建 Session**：绑定 Agent 与 Environment，得到 `sesn_xxx`。保存业务会话与 Session ID 的映射，同一 Session 支持多轮交互并保留上下文。
4. **建立 SSE 连接**：`GET /sessions/{id}/events/stream`，携带 `Accept: text/event-stream`。**确认 HTTP 连接就绪（2xx + 正确 Content-Type）后**再提交任务。
5. **发送 Event 并读取结果**：向 `POST /sessions/{id}/events` 提交 `input`，从 SSE 流中按 `session_status` 事件判断结果。

最小 curl 示例：

```bash
export DASHSCOPE_API_KEY="sk-xxx"
export AGENTSTUDIO_URL="https://ws_xxxxxxxxxxxx.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio"

curl -fsS -X POST "$AGENTSTUDIO_URL/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name":"quickstart-coder","model":{"id":"qwen-plus"},"system":"你是一位 Python 专家。"}'
```

### Session 状态判定

根据 `session_status` 事件的 `content[].data.session_status` 与 `content[].data.stop_reason` 判断：

| session_status | stop_reason | 含义与后续动作 |
| --- | --- | --- |
| `running` | `null` | 继续接收事件 |
| `idle` | `null` | 新建会话可能空闲，不能据此认定任务已完成 |
| `idle` | `end_turn` | 本轮正常完成，可复用 Session 发起下一轮 |
| `idle` | `requires_action` | 等待工具审批，需处理审批或中断本轮，不是执行成功 |
| `idle` | `retries_exhausted` | 重试耗尽，本轮失败，先查看错误再发起下一轮 |
| `terminated` | 不解读 | 会话已终止，不能继续 |

Message 顶层的 `status=completed` 表示消息完整性，**不是** Session 状态。

## 错误处理

错误响应结构（`request_id` 与响应头 `x-request-id` 一致），详见 [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md)：

```json
{
  "type": "error",
  "error": {"code": "AGENT_001", "message": "智能体不存在"},
  "request_id": "35feaacc-7914-948f-a38e-010bf8095bc1"
}
```

常见错误码：

| code | HTTP | 说明 |
| --- | --- | --- |
| `AGENT_001` | 404 | 智能体不存在 |
| `400` | 400 | 参数校验失败，`message` 给出具体原因 |
| `InvalidApiKey` | 401 | 未携带或 API Key 无效（网关层） |
| `Endpoint.AccessDenied` | 403 | 工作空间不存在或无权限（网关层） |
| `BadRequest.IllegalEndpoint` | 400 | 工作空间路由无效（网关层） |

> **注意**：鉴权与工作空间路由类错误由网关直接返回，响应为扁平结构 `{"request_id", "code", "message"}`；业务错误由服务返回，错误码位于 `error.code`。客户端解析时需兼容两种结构。

其他常见 HTTP 状态码：409（资源状态不允许该操作）、429（请求过于频繁）、500（服务内部异常）。排查问题时使用 `request_id` 定位请求。

## 限制与注意事项

- **地域限制**：当前仅支持 `cn-beijing`。
- **环境预热**：Environment 配置了 `apt`/`pip`/`npm` 预装包时，安装可能需要数分钟以上；预热完成前创建 Session 会被拒绝，返回 `invalid_parameter`（`The environment is still being prepared...`）。
- **SSE 不回放历史**：事件流只推送实时事件，必须先建连再提交任务；断线重连需自行补齐历史（`GET /sessions/{id}/events`）。Ctrl+C 只关闭订阅，不会终止 Session。
- **SDK 行为差异**：Python SDK 1.27.7 的 `stream()` 在返回前同步打开 HTTP 流，可先进入流上下文再 `send()`；Java SDK 2.23.2 的 `AgentStudioEventStream` 异步建连且无公开的就绪等待接口，官方示例改用 `HttpURLConnection` 接收 SSE、检查响应头后再通过 SDK 发送。Java 侧 `Message`、`ClientEvents` 位于 `.message` 包，流类位于 `.resource` 包，不在 `.model` 包中。
- **超时不等于失败**：客户端超时后不要自动重发任务，应先查询 Session 状态与事件历史。
- **安全**：API Key 具有账号级权限，妥善保管；凭据类敏感信息建议使用 Vault / Credential 资源管理。

## 来源文档

- [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-authentication)
- [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-overview)
- [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api)
- [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-errors)
- [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quickstart)


