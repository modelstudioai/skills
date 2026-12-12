# managed agents api

Managed Agents API 是阿里云百炼提供的智能体托管运行时，由平台托管会话（Session）、沙箱环境（Environment）、工具执行与事件流，开发者只需通过 REST 或 DashScope SDK 提交任务并消费事件。本文汇总接入所需的 Endpoint、鉴权、资源模型、关键参数与调用顺序，并标注已知的版本与取值限制。完整接口目录见 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md)。

## 功能与资源模型

平台以资源化方式组织智能体运行时，主要资源如下（详见 [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) 目录）：

| 资源 | 作用 |
| --- | --- |
| Agent | 智能体定义：名称、模型、系统提示词，创建一次长期复用 |
| Environment | 执行沙箱（`config.type=cloud`），可配置 `apt`/`pip`/`npm` 预装包 |
| Session / Event | 会话与事件流，支持多轮上下文、SSE 订阅 |
| Dynamic Workflow | 动态工作流 |
| File / Memory Store | 文件与记忆存储 |
| Skill / Vault / Credential | 技能、密钥库与凭证 |
| Deployment / Webhook / Usage | 部署、回调与用量 |

**模型**：Agent 通过 `model` 字段指定模型（REST 为 `model.id`，SDK 可直接传字符串）。原始文档仅以 `qwen-plus` 作为示例，未给出完整可用模型清单，实际可选模型请以控制台与 Agent 接口文档为准。

## 接入准备

### Endpoint

基地址按工作空间与地域拼装（见 [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md)）：

```text
https://{workspace_id}.{region}.maas.aliyuncs.com/api/v1/agentstudio
```

- `workspace_id`：控制台右上角下拉菜单获取，形如 `ws_xxxxxxxxxxxx`
- `region`：**当前仅支持 `cn-beijing`**

### 认证

采用 API Key 鉴权，所有请求通过 HTTP Header 携带，一个 Key 可访问其归属工作空间下的全部资源（见 [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md)）：

```text
Authorization: Bearer <your-api-key>
```

- 在百炼控制台 **API Key** 页面创建并复制 Key，建议导出为环境变量 `DASHSCOPE_API_KEY`
- 阿里云主账号可直接调用；RAM 子账号需先获得授权，权限范围由控制台配置
- API Key 具有账号级权限，禁止提交到代码仓库或公开分享

### SDK 版本

| 能力 | Python SDK | Java SDK |
| --- | --- | --- |
| Managed Agents 基础模块 | ≥ 1.26.2 | ≥ 2.22.24 |
| 会话级配置覆盖（`agent` 对象与 patch）、会话级 MCP 请求头（`mcp_configs`） | ≥ 1.27.7 | ≥ 2.23.2 |

直接调用 REST 接口不受上述 SDK 版本限制。安装：`pip install dashscope` / Maven 依赖 `com.alibaba:dashscope-sdk-java`。

> **注意**：[概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md) 给出的安装命令未固定版本（`pip install dashscope`、Maven 依赖无 `<version>`），而 [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md) 的示例固定使用 Python 1.27.7 / Java 2.23.2。复现示例时请显式指定版本，避免落到仅满足最低版本的旧包上。

## 关键参数

### 请求与响应约定

- 请求体为 JSON，`Content-Type: application/json`
- 每次响应携带 `x-request-id` 头，与错误体中的 `request_id` 一致，用于定位请求
- 列表分页：`limit` 默认 20、最大 100；`page` 首次不传，后续传上一次响应的 `next_page`；响应不含 `next_page` 即末页

> **注意**：会话资源列表是例外，`limit` 取值 1～1000、默认 100。错误码文档中的通用提示 `limit must be between 1 and 100` 只适用于普通列表端点，不要据此校验 Session 列表。

### 创建资源的核心字段

| 步骤 | 端点 | 关键字段 |
| --- | --- | --- |
| 创建 Agent | `POST /agents` | `name`、`model`（REST `{"id": "qwen-plus"}`）、系统提示词：REST `system` / Python `system_prompt` / Java `systemPrompt` |
| 创建 Environment | `POST /environments` | `name`、`config.type=cloud`，可选预装包 |
| 创建 Session | `POST /sessions` | `agent={"type":"agent","id":AGENT_ID}`、`environment_id` |
| 订阅事件 | `GET /sessions/{id}/events/stream` | Header `Accept: text/event-stream` |
| 提交任务 | `POST /sessions/{id}/events` | `input`：`role=user`、`type=message`、`content=[{"type":"text","text":...}]` |

返回的 ID 前缀分别为 `agent_xxx`、`env_xxx`、`sesn_xxx`。

## 使用方式

标准调用链路（完整可运行示例见 [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md)）：

1. 导出 `DASHSCOPE_API_KEY` 与 `AGENTSTUDIO_URL`，全程保持同一工作空间。
2. 创建 Agent 与 Environment（两者通常只创建一次并长期复用）。
3. 创建 Session，并在业务侧保存「业务会话 ↔ Session ID」映射；同一 Session 支持多轮交互并保留上下文。
4. **先建立 SSE 连接并确认 HTTP 就绪**（2xx 且 `Content-Type: text/event-stream`），再提交任务。
5. `POST /sessions/{id}/events` 返回 200 仅表示输入已入队，执行异步进入 `running`；结果只通过 SSE 推送，不在 POST 响应中返回。

最小 curl 示例：

```bash
curl -N -i "$AGENTSTUDIO_URL/sessions/$SESSION_ID/events/stream" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Accept: text/event-stream"
```

### 结果判定

依据 `session_status` 事件的 `content[].data.session_status` 与 `content[].data.stop_reason`（Python 对应 `event.session_status`、`event.stop_reason`）：

| Session 状态 | 停止原因 | 含义与后续动作 |
| --- | --- | --- |
| `running` | `null` | 继续接收事件 |
| `idle` | `null` | 可能是新建会话的空闲态，不能据此认定任务完成 |
| `idle` | `end_turn` | 本轮正常完成，可复用同一 Session 发起下一轮 |
| `idle` | `requires_action` | 等待工具审批，需处理审批或中断本轮，**不是成功** |
| `idle` | `retries_exhausted` | 重试耗尽，本轮失败，先查看错误再发起下一轮 |
| `terminated` | 不解读 | 会话已终止，不能继续 |

Message 顶层的 `status=completed` 表示消息完整性，**不代表 Session 状态**。

### SDK 差异

- Python：`Client` 上下文负责关闭 HTTP 客户端；1.27.7 的 `stream()` 在返回前同步打开 HTTP 流，可先进入流上下文再 `send()`。
- Java：2.23.2 的 `AgentStudioEventStream` 异步建连且无公开的就绪等待接口，示例改用 `HttpURLConnection` 接收 SSE、校验响应头后再用 SDK 发送；`Message`、`ClientEvents` 在 `.message` 包，流类在 `.resource` 包（不在 `.model`）；示例使用 `Map.of`，需 JDK 9+。

## 错误处理

业务错误响应结构（见 [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md)）：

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

> **注意**：网关层（鉴权、工作空间路由）返回的是扁平结构 `{"request_id","code","message"}`，业务错误才是嵌套的 `error.code`。客户端解析需兼容两种结构，不能统一按 `error.code` 取值。

常见 HTTP 状态码：400 参数问题、401 Key 无效、403 无权限、404 资源不存在、409 当前资源状态不允许该操作、429 请求过于频繁、500 服务内部异常。

## 限制与注意事项

- **地域限制**：Endpoint 的 `region` 当前仅支持 `cn-beijing`。
- **环境预热**：Environment 追加 `apt`/`pip`/`npm` 包后安装可能耗时数分钟；预热未完成时创建 Session 会被拒绝，返回 `invalid_parameter`：`The environment is still being prepared...`。需等待就绪后重试。
- **SSE 不回放历史**：流只推送实时事件，先提交任务再建连会丢事件；断线重连需自行补齐历史。`Ctrl+C` 只关闭当前订阅，不会终止 Session。
- **会话回到 `idle` 不等于任务成功**：必须结合 `stop_reason` 判断，尤其区分 `requires_action` 与 `retries_exhausted`。
- **超时不自动重发**：Java 示例不保证恰在 120 秒墙钟时刻退出，超时结果保持 `UNKNOWN`；应先查询 Session 状态与事件历史，再决定是否重试。
- **凭证安全**：API Key 为账号级权限，仅通过环境变量或密钥管理服务注入。

> **注意**：[快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md) 中「API Key 创建详见 API 总览与认证」的链接实际指向概览页，而 API Key 的创建与权限说明位于 [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md)，查阅时以认证页为准。

## 来源文档

- [认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-authentication)
- [Managed Agent API](../../raw/application-api-reference/managed-agents-api.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api)
- [概览](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-overview)
- [Managed Agent API 错误码](../../raw/application-api-reference/managed-agents-api/managed-agents-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-api-errors)
- [快速开始](../../raw/application-api-reference/managed-agents-api/managed-agents-quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/managed-agents-quickstart)


