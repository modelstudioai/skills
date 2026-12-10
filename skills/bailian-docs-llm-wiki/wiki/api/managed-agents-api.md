# managed agents api

Managed Agents API 是阿里云百炼提供的智能体托管运行时，由平台托管会话（Session）、沙箱环境（Environment）、工具执行与事件流，开发者只需通过 REST 或 DashScope SDK 提交任务并消费事件。本文汇总接入前提、Endpoint 与认证、核心资源与参数、端到端调用流程以及错误处理与限制，详细字段以各子接口文档为准。

## 功能与资源模型

API 按资源划分为多个模块，完整目录见 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md)：

| 模块 | 用途 |
| --- | --- |
| Agent | 智能体定义（模型、系统提示词等），一次创建长期复用 |
| Environment | 执行沙箱环境（`config.type=cloud`，可预装 apt/pip/npm 包） |
| Session and Event | 会话生命周期、任务提交与 SSE 事件流 |
| Dynamic Workflow | 动态工作流 |
| File / Memory Store | 文件与记忆存储 |
| Skill / Vault / Credential | 技能、密钥库与凭证 |
| Deployment / Webhook / Usage | 部署、回调与用量统计 |

模型通过 Agent 的 `model` 字段指定，官方示例使用 `qwen-plus`（REST 为 `model: {"id": "qwen-plus"}`，SDK 可直接传字符串）。平台负责工具执行与审批流转，会话状态中包含 `requires_action`（等待工具审批）等停止原因。

## 接入前提与 Endpoint

1. 开通百炼并在控制台创建 API Key（形如 `sk-xxx`）。
2. 在控制台右上角下拉菜单获取工作空间 ID（形如 `ws_xxxxxxxxxxxx`）。
3. 按工作空间与地域拼装基地址（当前地域仅支持 `cn-beijing`）：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio
```

认证方式为 API Key，所有请求通过 Header 携带，详见 [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md)：

```bash
export DASHSCOPE_API_KEY="sk-xxx"
export AGENTSTUDIO_URL="https://ws_xxxxxxxxxxxx.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio"

curl "$AGENTSTUDIO_URL/agents" -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

权限：主账号可直接调用全部接口；RAM 子账号需先获得授权，API Key 的权限范围由控制台配置。

> **注意**：[认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md) 中一处描述为「一个 Key 可访问其归属工作空间下的全部资源」，另一处警告为「API Key 具有账号级权限」。以控制台实际配置的权限范围为准，并按最严格假设保管 Key（勿提交到代码仓库）。

## 关键参数

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `name` | Agent / Environment 创建 | 资源名称 |
| `model` | Agent 创建 | REST `{"id": "qwen-plus"}`；Python/Java 可传 `"qwen-plus"` |
| 系统提示词 | Agent 创建 | REST `system`、Python `system_prompt`、Java `systemPrompt` |
| `config.type` | Environment 创建 | `cloud` 表示云端托管沙箱 |
| `agent` | Session 创建 | `{"type": "agent", "id": "agent_xxx"}` |
| `environment_id` | Session 创建 | 绑定的环境 ID（`env_xxx`） |
| `input` | `POST /sessions/{id}/events` | 事件数组，元素为 `{"role":"user","type":"message","content":[{"type":"text","text":"..."}]}` |
| `agent` 覆盖 / `mcp_configs` | Session 级 | 会话级智能体配置覆盖（含 patch）与会话级 MCP 请求头，有 SDK 版本门槛 |
| `limit` / `page` | 列表端点 | 默认 `limit=20`、最大 100；`page` 首次不传，后续传上次响应的 `next_page`，响应无 `next_page` 即末页 |

请求体为 JSON（`Content-Type: application/json`）；每次响应携带 `x-request-id`，可用于定位请求。约定见 [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md)。

> **注意**：分页上限存在不一致——通用列表端点为 `limit` 1～100（默认 20），而会话资源列表为 1～1000（默认 100）；[Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md) 中的示例报错文案却是 `limit must be between 1 and 100`。对会话列表请以实际接口返回为准，不要硬编码 100 上限。

## 使用方式

### SDK 版本要求

- Managed Agents 模块：Python SDK ≥ **1.26.2**，Java SDK ≥ **2.22.24**。
- 会话级 `agent` 覆盖与 `mcp_configs`：Python SDK ≥ **1.27.7**，Java SDK ≥ **2.23.2**；直接调用 REST 不受此限制。
- 官方快速开始示例固定使用 Python 1.27.7 / Java 2.23.2（Java 示例使用 `Map.of`，需 JDK 9+）。

```bash
pip install dashscope==1.27.7
```

### 端到端流程

完整可运行示例（curl 双终端、Python、Java）见 [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md)。核心顺序：

1. `POST /agents` 创建 Agent → `agent_xxx`（长期复用）。
2. `POST /environments` 创建 Environment（`config.type=cloud`）→ `env_xxx`（长期复用）。
3. `POST /sessions` 绑定 `agent` 与 `environment_id` → `sesn_xxx`；在业务侧保存「业务会话 ↔ Session ID」映射。
4. `GET /sessions/{id}/events/stream`（`Accept: text/event-stream`）建立 SSE，**确认 HTTP 2xx 且 `Content-Type: text/event-stream` 后**再提交任务。
5. `POST /sessions/{id}/events` 提交 `input`。HTTP 200 仅表示输入已入队，执行异步进入 `running`，结果只从 SSE 读取，不在 POST 响应中返回。

Python 最小示例：

```python
import os
from dashscope.agentstudio import Client
from dashscope.agentstudio.types import user_message

with Client(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url=os.environ["AGENTSTUDIO_URL"],
    workspace="ws_xxxxxxxxxxxx",
    region="cn-beijing",
) as client:
    agent = client.agents.create(name="quickstart-coder", model="qwen-plus",
                                 system_prompt="你是一位 Python 专家，直接输出可运行代码。")
    env = client.environments.create(name="quickstart-env", config={"type": "cloud"})
    session = client.sessions.create(
        agent={"type": "agent", "id": agent.id}, environment_id=env.id)

    with client.sessions.events.stream(session.id, timeout=120.0) as stream:
        client.sessions.events.send(session.id, events=[user_message("写一个去重排序函数")])
        for event in stream:
            if event.type != "session_status":
                continue
            reason = (event.stop_reason or {}).get("type")
            if event.session_status == "terminated":
                break
            if event.session_status == "idle" and reason in (
                "end_turn", "requires_action", "retries_exhausted"):
                break
```

### 判定本轮结果

依据 `session_status` 事件的 `content[].data.session_status` 与 `content[].data.stop_reason`（Python 对应可空的 `event.session_status` / `event.stop_reason`）：

| Session 状态 | 停止原因 | 含义与后续动作 |
| --- | --- | --- |
| `running` | `null` | 继续接收事件 |
| `idle` | `null` | 新建会话可能即为空闲，**不能**据此判定任务已完成 |
| `idle` | `end_turn` | 本轮正常完成，可复用同一 Session 发起下一轮 |
| `idle` | `requires_action` | 等待工具审批，需处理审批或中断本轮，非成功 |
| `idle` | `retries_exhausted` | 重试耗尽，本轮失败，先查看错误事件 |
| `terminated` | 不解读 | 会话已终止，不能继续 |

Message 顶层的 `status=completed` 表示消息完整性，**不是** Session 状态。

## 错误处理

业务错误响应结构（`request_id` 与响应头 `x-request-id` 一致）：

```json
{
  "type": "error",
  "error": {"code": "AGENT_001", "message": "智能体不存在"},
  "request_id": "35feaacc-7914-948f-a38e-010bf8095bc1"
}
```

| code | HTTP | 说明 |
| --- | --- | --- |
| `AGENT_001` | 404 | 智能体不存在 |
| `400` | 400 | 参数校验失败，`message` 给出具体原因 |
| `InvalidApiKey` | 401 | 未携带或 API Key 无效（网关层） |
| `Endpoint.AccessDenied` | 403 | 工作空间不存在或无权限（网关层） |
| `BadRequest.IllegalEndpoint` | 400 | 工作空间路由无效（网关层） |

HTTP 语义：400 参数问题、401 Key 无效、403 工作空间无权限、404 资源不存在、409 当前资源状态不允许该操作、429 请求过频、500 服务异常。

> **注意**：网关层（鉴权、工作空间路由）错误返回**扁平结构** `{"request_id","code","message"}`，业务错误才是嵌套的 `error.code`。客户端解析需兼容两种结构；另外错误码表中 `400` 既是 HTTP 状态码又被列为 `code`，不要依赖该值做分支判断，应以 HTTP 状态码 + `message` 为准。详见 [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md)。

## 限制与注意事项

- **地域**：Endpoint 的 `region` 当前仅支持 `cn-beijing`；同一链路的操作需保持同一工作空间。
- **SSE 不回放历史**：事件流只推送实时事件，必须先建流再提交任务；断线重连需自行补齐历史事件。Ctrl+C 只关闭订阅，不会终止 Session。
- **Java SDK 建流是异步的**：`AgentStudioEventStream`（2.23.2）无公开的连接就绪等待接口，官方示例改用 `HttpURLConnection` 校验响应头后再用 SDK 发送。Python 1.27.7 的 `stream()` 在返回前同步打开 HTTP 流。
- **Java 包路径**：`Message`、`ClientEvents` 在 `.message` 包，流类在 `.resource` 包，不在 `.model` 包。
- **环境预热**：Environment 追加 `apt`/`pip`/`npm` 预装包时安装可能耗时数分钟；预热未完成前创建 Session 会被拒绝，返回 `invalid_parameter`：`The environment is still being prepared...`。
- **会话复用**：Session 回到 `idle` 不会被删除，支持多轮上下文；不要为每轮任务新建 Session。
- **超时不等于失败**：客户端墙钟超时（如 120s）后结果应视为 `UNKNOWN`，先查询 Session 状态与事件历史，**不要自动重发任务**。
- **文档命名不一致**：快速开始页把概览页引用为「API 总览与认证」，实际对应 [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md) 与认证两篇，检索时注意。

## 来源文档

- [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api)
- [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-overview)
- [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-authentication)
- [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quickstart)
- [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-errors)


