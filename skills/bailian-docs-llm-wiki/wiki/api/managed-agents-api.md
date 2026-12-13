# managed agents api

Managed Agents API 是阿里云百炼提供的智能体托管运行时，平台负责托管会话、沙箱、工具执行与事件流，开发者只需通过 REST 接口或 DashScope SDK 创建 Agent、Environment 与 Session，并以 SSE 方式接收执行事件。接口按资源划分为 Agent、Session/Event、Environment、File、Memory Store、Skill、Vault、Credential、Deployment、Webhook、Usage 等模块，完整目录见 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md)。本文汇总接入方式、关键参数、调用流程与常见限制。

## 资源与接口组成

| 模块 | 用途 |
| --- | --- |
| Agent | 定义模型、系统提示词等智能体配置，通常创建一次长期复用 |
| Environment | 运行沙箱环境（如 `config.type=cloud`），可预装 apt/pip/npm 包 |
| Session and Event | 会话生命周期、任务提交（`POST /sessions/{id}/events`）与事件流订阅 |
| Dynamic Workflow | 动态工作流编排 |
| File / Memory Store | 文件与记忆存储 |
| Skill / Vault / Credential | 技能、密钥库与凭证管理 |
| Deployment / Webhook / Usage | 部署、回调通知与用量查询 |

各模块的具体端点与字段以对应子文档为准，索引见 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md)。

## 接入准备

### 1. 前提条件

- 已开通阿里云百炼并创建 API Key（形如 `sk-xxx`）。
- 获取工作空间 ID：控制台右上角下拉菜单查看，形如 `ws_xxxxxxxxxxxx`。

详见 [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md)。

### 2. Endpoint

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio
```

- `workspace_id`：工作空间 ID。
- `region`：地域 ID，**当前仅支持 `cn-beijing`**。

### 3. 认证

采用 API Key 鉴权，所有请求通过 HTTP Header 携带：

```text
Authorization: Bearer <your-api-key>
```

建议将 Key 写入环境变量（如 `DASHSCOPE_API_KEY`），不要提交到代码仓库：

```bash
curl "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

权限方面：阿里云主账号可直接调用所有接口；RAM 子账号需先获得授权；API Key 的权限范围由控制台配置。详见 [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md)。

> **注意**：[认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md) 中同时出现「一个 Key 可访问其归属工作空间下的全部资源」与「API Key 具有账号级权限」两种表述，二者口径不一致。实际权限范围请以控制台配置为准，并按最小权限原则分发 Key。

### 4. SDK 版本

| 能力 | Python SDK | Java SDK |
| --- | --- | --- |
| Managed Agents 基础模块 | ≥ 1.26.2 | ≥ 2.22.24 |
| 会话级配置覆盖（`agent` 对象与 patch）、会话级 MCP 请求头（`mcp_configs`） | ≥ 1.27.7 | ≥ 2.23.2 |

直接调用 REST 接口不受 SDK 版本限制。安装：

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

> **注意**：[快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md) 的示例固定使用 Python 1.27.7 / Java 2.23.2，而 [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md) 给出的最低版本为 1.26.2 / 2.22.24。若使用会话级覆盖或 `mcp_configs`，必须按高版本要求安装，否则示例无法运行。

## 关键参数

### 请求与响应约定

- 请求体为 JSON，`Content-Type: application/json`。
- 每次响应携带 `x-request-id` 头，可用于定位请求。
- 列表端点分页：`limit` 默认 20、最大 100；`page` 首次不传，后续传上一次响应的 `next_page`；响应不含 `next_page` 表示末页。
- **会话资源列表例外**：`limit` 取值 1～1000，默认 100。

### 创建资源的核心字段

| 资源 | 字段 | 说明 |
| --- | --- | --- |
| Agent | `name` | 名称，如 `quickstart-coder` |
| Agent | `model` | REST 为 `{"id": "qwen-plus"}`；Python/Java SDK 可直接传字符串 `"qwen-plus"` |
| Agent | 系统提示词 | REST `system`、Python `system_prompt`、Java `systemPrompt` |
| Environment | `name`、`config.type` | 如 `{"type": "cloud"}`；可选预装 `apt`/`pip`/`npm` 包 |
| Session | `agent` | `{"type": "agent", "id": "agent_xxx"}` |
| Session | `environment_id` | `env_xxx` |
| Event | `input` | 消息数组，元素含 `role`、`type=message`、`content`（如 `{"type":"text","text":"..."}`） |

资源 ID 前缀：Agent 为 `agent_xxx`，Environment 为 `env_xxx`，Session 为 `sesn_xxx`。

## 使用方式

标准调用链路为五步（参见 [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md)）：

1. **创建 Agent**：`POST /agents`，指定 `name`、`model`、系统提示词。
2. **创建 Environment**：`POST /environments`，`config.type=cloud`。
3. **创建 Session**：`POST /sessions`，绑定 `agent` 与 `environment_id`；保存业务会话与 Session ID 的映射。
4. **建立 SSE 连接**：`GET /sessions/{id}/events/stream`，`Accept: text/event-stream`，**确认 HTTP 连接就绪后**再提交任务。
5. **提交任务并读取结果**：`POST /sessions/{id}/events` 提交 `input`；HTTP 200 仅表示输入已入队，结果通过 SSE 异步返回。

环境变量准备：

```bash
export DASHSCOPE_API_KEY="sk-xxx"
export AGENTSTUDIO_URL="https://ws_xxxxxxxxxxxx.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio"
```

创建资源（curl + jq）：

```bash
AGENT_ID=$(curl -fsS -X POST "$AGENTSTUDIO_URL/agents" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"name":"quickstart-coder","model":{"id":"qwen-plus"},"system":"你是一位 Python 专家。"}' | jq -er '.id')

ENV_ID=$(curl -fsS -X POST "$AGENTSTUDIO_URL/environments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "Content-Type: application/json" \
  -d '{"name":"quickstart-env","config":{"type":"cloud"}}' | jq -er '.id')

SESSION_ID=$(curl -fsS -X POST "$AGENTSTUDIO_URL/sessions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "Content-Type: application/json" \
  -d "{\"agent\":{\"type\":\"agent\",\"id\":\"$AGENT_ID\"},\"environment_id\":\"$ENV_ID\"}" | jq -er '.id')
```

先订阅事件流（保持连接），再提交任务：

```bash
# 终端 A：订阅
curl -N -i "$AGENTSTUDIO_URL/sessions/$SESSION_ID/events/stream" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "Accept: text/event-stream"

# 终端 B：连接就绪后提交
curl -fsS -X POST "$AGENTSTUDIO_URL/sessions/$SESSION_ID/events" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "Content-Type: application/json" \
  -d '{"input":[{"role":"user","type":"message","content":[{"type":"text","text":"写一个去重排序的 Python 函数。"}]}]}'
```

Python SDK 示例（先进入流上下文，再 `send()`）：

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
                                 system_prompt="你是一位 Python 专家。")
    env = client.environments.create(name="quickstart-env", config={"type": "cloud"})
    session = client.sessions.create(
        agent={"type": "agent", "id": agent.id}, environment_id=env.id)

    with client.sessions.events.stream(session.id, timeout=120.0) as stream:
        client.sessions.events.send(session.id, events=[user_message("写一个去重排序的 Python 函数。")])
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

### 判定执行结果

依据 `session_status` 事件的 `content[].data.session_status` 与 `content[].data.stop_reason`（Python 对应 `event.session_status`、`event.stop_reason`）：

| Session 状态 | 停止原因 | 含义与后续动作 |
| --- | --- | --- |
| `running` | `null` | 继续接收事件 |
| `idle` | `null` | 新建会话可能即为空闲，**不能据此认定任务已完成** |
| `idle` | `end_turn` | 本轮正常完成，可复用同一 Session 发起下一轮 |
| `idle` | `requires_action` | 等待工具审批，需处理审批或中断本轮，不是成功 |
| `idle` | `retries_exhausted` | 重试耗尽，本轮失败，先查看错误再发起下一轮 |
| `terminated` | 不解读 | 会话已终止，不能继续 |

Message 顶层的 `status=completed` 表示消息完整性，**不代表 Session 状态**。

## 错误处理

业务错误响应结构：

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

常见 HTTP 状态码：400 参数问题、401 Key 无效、403 工作空间无权限、404 资源不存在、409 当前资源状态不允许该操作、429 请求过于频繁、500 服务内部异常。

鉴权与路由类错误由网关直接返回，结构为扁平的 `{"request_id","code","message"}`；业务错误由服务返回，错误码位于 `error.code`。客户端需兼容两种结构。完整说明见 [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md)。

> **注意**：错误码文档中的示例 `limit must be between 1 and 100` 仅适用于通用列表端点；会话资源列表的 `limit` 上限为 1000（默认 100），排查分页报错时请以资源类型区分。

## 限制与注意事项

- **地域限制**：Endpoint 的 `region` 当前仅支持 `cn-beijing`，且必须与 API Key 归属工作空间匹配，否则返回网关层路由/权限错误。
- **环境预热**：Environment 配置 `apt`/`pip`/`npm` 预装包后，安装可能耗时数分钟。预热未完成时创建 Session 会被拒绝，返回 `invalid_parameter`：`The environment is still being prepared. Please wait until it is ready and try again.`
- **SSE 不回放历史**：事件流仅推送实时事件，必须先确认连接就绪（HTTP 2xx 且 `Content-Type: text/event-stream`）再提交任务，否则会丢失早期事件；断线重连需自行补齐历史。
- **Java SDK 流为异步建连**：`AgentStudioEventStream` 未公开连接就绪等待接口，建议用 `HttpURLConnection` 自行校验响应头后再通过 SDK 发送任务。Java 侧 `Message`、`ClientEvents` 位于 `.message` 包，流类位于 `.resource`，不在 `.model` 包。
- **Python 与 Java 语义差异**：Python SDK 1.27.7 的 `stream()` 在返回前同步打开 HTTP 流，可先进流上下文再 `send()`；Java 示例的超时不保证精确在墙钟 120 秒退出，超时结果应视为 `UNKNOWN`，先查询 Session 状态与事件历史，**不要自动重发任务**。
- **资源复用**：Agent 与 Environment 通常只创建一次长期复用；同一 Session 支持多轮交互并保留上下文，回到 `idle` 不会删除会话。`Ctrl+C` 只关闭当前 SSE 订阅，不会终止 Session。
- **排障**：保留响应头 `x-request-id` / 响应体 `request_id` 用于定位请求。

## 来源文档

- [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api)
- [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-authentication)
- [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-overview)
- [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quickstart)
- [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-errors)


