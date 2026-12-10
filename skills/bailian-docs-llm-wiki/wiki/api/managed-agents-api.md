# managed agents api

Managed Agents API 是阿里云百炼提供的智能体托管运行时，平台负责会话管理、沙箱执行、工具调用与事件流推送。开发者通过 REST 接口或 SDK 创建 Agent、绑定运行环境（Environment）、开启 Session 并以 SSE 方式接收执行结果，无需自行维护推理与工具执行的底层基础设施。本文汇总接入前提、认证方式、核心资源模型、关键参数与常见限制，供快速集成参考。完整接口清单见 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md)。

## 前提条件与 Endpoint

接入前需完成两项准备（详见 [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md)）：

1. 开通阿里云百炼并创建 API Key（形如 `sk-xxx`）。
2. 获取工作空间 ID：在百炼控制台右上角下拉菜单查看，形如 `ws_xxxxxxxxxxxx`。

API 基地址按工作空间与地域拼装：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio
```

- `workspace_id`：工作空间 ID。
- `region`：地域 ID，**当前仅支持 `cn-beijing`**。

建议将 Key 与 Endpoint 导出为环境变量复用：

```bash
export DASHSCOPE_API_KEY="sk-xxx"
export AGENTSTUDIO_URL="https://ws_xxxxxxxxxxxx.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio"
```

## 认证

采用 **API Key** 鉴权，所有请求通过 HTTP Header 携带，一个 Key 可访问其归属工作空间下的全部资源（详见 [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md)）：

```text
Authorization: Bearer <your-api-key>
```

权限说明：

- **主账号**可直接调用所有接口；**RAM 子账号**需获得相应授权后调用。
- API Key 的权限范围由控制台配置。

> **注意**：API Key 具有账号级权限，请妥善保管，不要在公开渠道分享或提交到代码仓库。

## 核心资源与功能

Managed Agents 以资源为中心组织，主要模块包括：

| 资源 | 作用 |
| --- | --- |
| Agent | 定义模型、系统提示词等智能体配置，通常创建一次长期复用 |
| Environment | 运行沙箱环境（如 `config.type=cloud`），独立管理、长期复用 |
| Session / Event | 会话与事件流，同一 Session 支持多轮交互并保留上下文 |
| Dynamic Workflow | 动态工作流编排 |
| File / Memory Store | 文件与记忆存储 |
| Skill / Vault / Credential | 技能、密钥库与凭据管理 |
| Deployment / Webhook / Usage | 部署、回调与用量统计 |

各资源的详细字段见对应子接口文档，入口汇总于 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md)。

### 支持的模型

Agent 通过 `model` 字段指定推理模型，快速开始示例使用 `qwen-plus`。REST 中写作 `model: {"id": "qwen-plus"}`，Python SDK 传 `model="qwen-plus"`，Java SDK 传 `.model("qwen-plus")`。

## 关键参数

### 系统提示词字段名差异

同一语义在不同接入方式下字段名不同，集成时需注意：

| 接入方式 | 字段名 |
| --- | --- |
| REST | `system` |
| Python SDK | `system_prompt` |
| Java SDK | `systemPrompt` |

### 分页

列表端点支持分页：

- `limit`：默认 20，最大 100。
- `page`：首次不传，后续传上一次响应的 `next_page`；响应不含 `next_page` 表示已是末页。

> **注意**：会话资源列表是分页规则的例外——`limit` 取值 1～1000，默认 100，与普通列表端点（默认 20、最大 100）不一致，编写通用分页逻辑时需单独处理。

### 请求与响应约定

- 请求体为 JSON，`Content-Type: application/json`。
- 每次响应携带 `x-request-id` 头，可用于定位具体请求。

## 使用方式

### SDK 版本要求

除直接调用 REST 外，可通过 Python 或 Java SDK 接入：

```bash
pip install dashscope
```

```xml
<dependency>
    <groupId>com.alibaba</groupId>
    <artifactId>dashscope-sdk-java</artifactId>
</dependency>
```

- Managed Agents 模块基础能力：Python SDK **v1.26.2+**、Java SDK **v2.22.24+**。
- 会话级智能体配置覆盖（`agent` 对象与 patch）和会话级 MCP 请求头（`mcp_configs`）：Python SDK **v1.27.7+**、Java SDK **v2.23.2+**。

> **注意**：上述较高版本要求仅针对 SDK；直接调用 REST 接口不受此限制。若已安装旧版本 SDK，请重新执行安装命令升级。

### 端到端流程

完整链路为：创建 Agent → 创建 Environment → 创建 Session → 建立 SSE 连接 → 发送 Event 并读取结果（详见 [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md)）。

1. **创建 Agent**：`POST /agents`，指定 `name`、`model`、系统提示词，返回 `agent_xxx`。
2. **创建 Environment**：`POST /environments`，以 `config.type=cloud` 创建，返回 `env_xxx`。
3. **创建 Session**：`POST /sessions`，绑定 `agent={"type":"agent","id":AGENT_ID}` 与 `environment_id`，返回 `sesn_xxx`。请保存业务会话与 Session ID 的映射。
4. **建立 SSE 连接**：`GET /sessions/{id}/events/stream`，携带 `Accept: text/event-stream`。**确认 HTTP 连接就绪后**再提交任务。
5. **发送 Event**：`POST /sessions/{id}/events` 提交 `input`（含用户 `message` 与 `text` 内容块）。HTTP 200 仅表示输入已入队，执行异步进入 `running`，结果通过 SSE 接收，**不在 POST 响应中返回**。

curl 最小示例：

```bash
# 订阅 SSE（终端 A，保持运行）
curl -N -i "$AGENTSTUDIO_URL/sessions/$SESSION_ID/events/stream" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Accept: text/event-stream"

# 连接就绪后提交任务（终端 B）
curl -fsS -X POST "$AGENTSTUDIO_URL/sessions/$SESSION_ID/events" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"input":[{"role":"user","type":"message","content":[{"type":"text","text":"你的任务"}]}]}'
```

### 判断执行结果

根据 `session_status` 事件的 `session_status` 与 `stop_reason` 判断本轮状态：

| Session 状态 | 停止原因 | 含义与后续动作 |
| --- | --- | --- |
| `running` | `null` | 继续接收事件 |
| `idle` | `null` | 新建会话可能空闲，不能据此认定任务已完成 |
| `idle` | `end_turn` | 本轮正常完成，可复用同一 Session 发起下一轮 |
| `idle` | `requires_action` | 等待工具审批，需处理审批或中断本轮，非执行成功 |
| `idle` | `retries_exhausted` | 重试耗尽，本轮失败，发起下一轮前先查看错误 |
| `terminated` | 不解读 | 会话已终止，不能继续 |

> **注意**：Message 顶层的 `status=completed` 表示消息完整性，**不是 Session 状态**，不要用它判断任务是否结束。

## 错误处理

出错时服务返回结构化错误，`request_id` 与响应头 `x-request-id` 一致（详见 [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md)）：

```json
{
  "type": "error",
  "error": { "code": "AGENT_001", "message": "智能体不存在" },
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

> **注意**：鉴权与工作空间路由类错误由**网关**直接返回，响应结构为扁平的 `{"request_id","code","message"}`；业务错误由**服务**返回，错误码位于 `error.code`。解析错误响应时需区分这两种结构。

常见 HTTP 状态码：400（参数问题）、401（Key 无效）、403（无权限）、404（资源不存在）、409（当前状态不允许该操作）、429（请求过于频繁）、500（服务内部异常）。排查问题时用 `request_id` 定位具体请求。

## 限制与注意事项

- **地域限制**：当前仅支持 `cn-beijing`。
- **环境预热**：若 Environment 追加 `apt`、`pip`、`npm` 预装包，安装可能耗时数分钟。预热完成前创建 Session 会被拒绝，返回 `invalid_parameter`（`The environment is still being prepared...`），需等待就绪后重试。
- **SSE 不回放历史**：事件流仅推送实时事件，断线重连需自行补齐历史；务必先确认连接就绪再提交任务，否则可能丢失早期事件。
- **SDK 连接行为差异**：Python SDK 1.27.7 的 `stream()` 在返回前同步打开 HTTP 流，可先进入流上下文再 `send()`；Java SDK 2.23.2 的 `AgentStudioEventStream` 异步建连且无公开的就绪等待接口，示例改用标准 `HttpURLConnection` 检查响应头后再通过 SDK 发送。
- **Java 包路径**：`Message`、`ClientEvents` 位于 `.message` 包，SDK 流类位于 `.resource`，均不在 `.model` 包中。
- **超时不自动重发**：Java 示例超时后结果保持 `UNKNOWN`，应先查询 Session 状态与事件历史，不要自动重发任务。
- **Ctrl+C 仅关闭订阅**：中断 SSE 订阅不会终止 Session，会话回到 `idle` 也不会删除上下文。

## 来源文档

- [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api)
- [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-overview)
- [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-authentication)
- [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-errors)
- [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quickstart)


