# flow agent api

Flow Agent API 是阿里云百炼平台面向应用调用与组件管理的接口集合，覆盖智能体应用、工作流应用的运行时调用，以及 Prompt 模板、长期记忆等组件的 CRUD 操作。该 API 分为两类网关：应用调用走 DashScope 网关（Bearer Token 鉴权），组件管理走阿里云 OpenAPI（AccessKey 签名鉴权），开发者需根据场景选择对应的接入方式。

## 接口分类与 Base URL

| 类别 | 网关 | Base URL | 鉴权方式 |
|------|------|----------|----------|
| 应用调用 | DashScope | `https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion`（DashScope API）<br>`https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses`（Responses API） | `Authorization: Bearer <API-Key>` |
| 组件类（Prompt 模板、长期记忆等） | 阿里云 OpenAPI | `bailian.{regionId}.aliyuncs.com` | AccessKey 签名（ACS3-HMAC-SHA256） |

详见 [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md) 和 [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md)。

> **注意**：概览文档中应用调用的 Base URL 描述为 `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，而实际 DashScope API 和 Responses API 参考文档中的请求地址均为 `https://dashscope.aliyuncs.com/...`。以各具体接口文档为准。

## 支持的应用类型与调用协议

### DashScope API

适用于**新版智能体应用（Agent 2.0）**、**旧版智能体应用**和**工作流应用**。

- HTTP 端点：`POST https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion`
- SDK：Python / Java DashScope SDK，默认 endpoint 已配置；可通过 `base_url` 自定义。
- 仅适用于**华北2（北京）**地域。

核心请求参数：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `app_id` | string | 是 | 应用 ID，HTTP 调用时放入 URL |
| `prompt` | string | 是 | 用户输入指令，HTTP 调用时放入 `input` 对象 |
| `session_id` | string | 否 | 会话标识，传入后自动携带云端对话历史；连续 1 小时无请求后失效 |
| `workspace` | string | 否 | 子业务空间 ID，HTTP 调用时通过 Header `X-DashScope-WorkSpace` 传递 |
| `stream` | boolean | 否 | 是否流式输出 |

参考：[新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-be3bf785ec80b8bd.md)、[工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-ab48d043a951dcb2.md)。

### Responses API（OpenAI 兼容模式）

可复用 OpenAI SDK 代码库，支持同步与异步两种模式。

**同步调用**：
- 端点：`POST https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses`
- SDK `base_url`：`https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1`
- `input` 支持字符串或消息数组（含 system/user/assistant 角色）。

**异步调用**：
- 设置 `background=True`，API 立即返回任务 ID。
- 通过 `retrieve` 方法轮询状态（`completed` / `failed` / `cancelled`）。
- 异步任务**不支持流式输出**。

```python
from openai import AsyncOpenAI

client = AsyncOpenAI(
    api_key="sk-xxx",
    base_url=f"https://dashscope.aliyuncs.com/api/v2/apps/agent/{app_id}/compatible-mode/v1/"
)
response = await client.responses.create(input="你好", background=True)
task_id = response.id
# 轮询 retrieve(task_id) 直到完成
```

参考：[同步调用 API 参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/synchronous-call-api-reference.md)、[异步调用API参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/asynchronous-call-api-reference.md)。

> **注意**：Responses API 的 `pre_response_id` / `conversation_id` 上下文功能尚未支持，当前需在每次请求中传递完整对话历史。

## 前置准备

1. **创建应用**：在控制台「应用管理」创建智能体或工作流应用，获取 APP ID。
2. **获取 API Key**：在控制台「密钥管理」创建，建议配置到环境变量 `DASHSCOPE_API_KEY`。
3. **获取 Workspace ID**（子业务空间场景）：通过控制台右上角图标查看，或使用 CLI `bl workspace list`，或通过 OpenAPI 查询。
4. **安装 SDK**（可选）：DashScope SDK 或 OpenAI Python SDK。

详见 [获取APP ID和Workspace ID](../../raw/application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md)。

## 组件类接口

组件类接口属于阿里云 OpenAPI（版本 `2023-12-29`），使用 AccessKey 签名鉴权，推荐通过阿里云 SDK 或 OpenAPI Explorer 调用。

### Prompt 模板

提供完整的 CRUD + 列表接口，路径格式 `/{workspaceId}/promptTemplates`。

| 操作 | 方法 | 路径 |
|------|------|------|
| 创建 | POST | `/{workspaceId}/promptTemplates` |
| 获取 | GET | `/{workspaceId}/promptTemplates/{promptTemplateId}` |
| 更新 | PATCH | `/{workspaceId}/promptTemplates/{promptTemplateId}` |
| 删除 | DELETE | `/{workspaceId}/promptTemplates/{promptTemplateId}` |
| 列表 | GET | `/{workspaceId}/promptTemplates` |

关键参数：
- `name`（string）：模板名称
- `content`（string）：模板内容，支持 `${variable}` 占位符
- 列表接口支持 `type`（System/Custom）、`maxResults`、`nextToken` 分页

限制：暂不支持文生图 Prompt 模板的创建。

### 长期记忆（旧）

分为**记忆体（Memory）**和**记忆片段（MemoryNode）**两层结构。

| 资源 | 操作 | 方法 | 路径 |
|------|------|------|------|
| Memory | 创建 | POST | `/{workspaceId}/memories` |
| Memory | 获取/更新/删除 | GET/PUT/DELETE | `/{workspaceId}/memories/{memoryId}` |
| Memory | 列表 | GET | `/{workspaceId}/memories` |
| MemoryNode | 创建 | POST | `/{workspaceId}/memories/{memoryId}/memoryNodes` |
| MemoryNode | 获取/更新/删除 | GET/PUT/DELETE | `/{workspaceId}/memories/{memoryId}/memoryNodes/{memoryNodeId}` |
| MemoryNode | 列表 | GET | `/{workspaceId}/memories/{memoryId}/memoryNodes` |

使用流程：先调用 CreateMemory 获取 `memoryId`，再在应用调用时传入该 ID；系统会根据对话自动创建 MemoryNode，也可手动调用 CreateMemoryNode。

关键约束：
- `description`：1~50 字符
- `content`（MemoryNode）：1~200 字符
- 所有长期记忆接口要求**两次请求间隔至少 1 秒**，否则触发限流
- 删除操作不可逆，记忆体及其所有节点将被永久删除
- 尚不支持通过 API 存储与管理用户画像

### 其他接口

| 接口 | 用途 |
|------|------|
| ApplyTempStorageLease | 申请临时文件上传许可（仅限高代码部署场景） |
| GetAlipayUrl | 获取应用支付宝打赏链接 |
| GetAlipayTransferStatus | 查询打赏状态 |

## 错误处理

两类接口的错误响应格式不同：

- **应用调用**：响应包含错误码、错误信息和 `request_id`。
- **组件类**：遵循阿里云 OpenAPI 统一结构，错误信息在 `Code` 和 `Message` 字段。

常见 HTTP 状态码：

| 状态码 | 含义 |
|--------|------|
| 400 | 参数缺失或格式错误 |
| 401 | 凭证无效或签名错误 |
| 403 | 无操作权限 |
| 404 | 资源不存在 |
| 429 | 请求过于频繁 |
| 500 | 服务内部异常 |

详见 [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md)。

## 限制与注意事项

1. **地域限制**：DashScope API 和 Responses API 当前仅适用于华北2（北京）地域。
2. **会话超时**：`session_id` 在连续 1 小时无请求后自动失效。
3. **异步不支持流式**：Responses API 异步模式下 `stream=true` 不可用。
4. **组件接口限流**：长期记忆相关接口需保证请求间隔 ≥ 1 秒。
5. **鉴权不可混用**：应用调用使用 Bearer Token，组件接口使用 AccessKey 签名，二者不互通。
6. **RAM 权限**：查询所有业务空间需主账号或具备 `AliyunBailianFullAccess` 权限的子账号。

## 来源文档

- [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-overview)
- [Flow Agent API](../../raw/application-api-reference/flow-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api)
- [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-authentication)
- [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-errors)
- [应用调用](../../raw/application-api-reference/flow-agent-api/application-call.md) · [官网](https://help.aliyun.com/zh/model-studio/application-call)
- [获取APP ID和Workspace ID](../../raw/application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md) · [官网](https://help.aliyun.com/zh/model-studio/obtain-the-app-id-and-workspace-id)
- [DashScope API](../../raw/application-api-reference/flow-agent-api/application-call/application-dashscope-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-dashscope-api-reference)
- [工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-ab48d043a951dcb2.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-and-workflow-application-api-reference)
- [新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-be3bf785ec80b8bd.md) · [官网](https://help.aliyun.com/zh/model-studio/new-agent-application-api-reference)
- [Responses API](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-responses-api)
- [同步调用 API 参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/synchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/synchronous-call-api-reference)
- [Prompt 模板](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-prompt-engineering.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-prompt-engineering)
- [异步调用API参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/asynchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/asynchronous-call-api-reference)
- [CreatePromptTemplate - 创建Prompt模板](../../raw/_short/api-bailian-2023-12-29-createprompttemplate-5d322a6c80396e15.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createprompttemplate)
- [GetPromptTemplate - 获取Prompt模板](../../raw/_short/api-bailian-2023-12-29-getprompttemplate-33268b72d11a1cac.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getprompttemplate)
- [UpdatePromptTemplate - 更新Prompt模板](../../raw/_short/api-bailian-2023-12-29-updateprompttemplate-e09e2567b2b8646d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateprompttemplate)
- [ListPromptTemplates - 获取Prompt模板列表](../../raw/_short/api-bailian-2023-12-29-listprompttemplates-16aa76e6889fef61.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listprompttemplates)
- [DeletePromptTemplate - 删除Prompt模板](../../raw/_short/api-bailian-2023-12-29-deleteprompttemplate-e7dac02713c2120e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteprompttemplate)
- [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-long-term-memory)
- [GetMemory - 获取长期记忆体](../../raw/_short/api-bailian-2023-12-29-getmemory-93a2074c0e9ce4e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemory)
- [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememory)
- [UpdateMemory - 更新长期记忆体](../../raw/_short/api-bailian-2023-12-29-updatememory-b92bc2a2bf604c38.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememory)
- [DeleteMemory - 删除长期记忆体](../../raw/_short/api-bailian-2023-12-29-deletememory-2e39ced8c987fad3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememory)
- [ListMemories - 获取长期记忆体列表](../../raw/_short/api-bailian-2023-12-29-listmemories-ca86cf5601eec468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemories)
- [GetMemoryNode - 获取记忆片段](../../raw/_short/api-bailian-2023-12-29-getmemorynode-c43110862c1879b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemorynode)
- [CreateMemoryNode - 创建记忆片段](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememorynode)
- [UpdateMemoryNode - 更新记忆片段](../../raw/_short/api-bailian-2023-12-29-updatememorynode-c71c6bef92b1ecc3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememorynode)
- [DeleteMemoryNode - 删除记忆片段](../../raw/_short/api-bailian-2023-12-29-deletememorynode-21f72ddcbaecd822.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememorynode)
- [ListMemoryNodes - 获取记忆片段列表](../../raw/_short/api-bailian-2023-12-29-listmemorynodes-ec6bee0a62fb4cb8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemorynodes)
- [其他](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-others.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-others)
- [GetAlipayUrl - 获取支付宝打赏URL](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-others/api-bailian-2023-12-29-getalipayurl.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipayurl)
- [GetAlipayTransferStatus - 查询支付宝打赏状态](../../raw/_short/api-bailian-2023-12-29-getalipaytransferstatus-1e6bc508cb390a4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipaytransferstatus)
- [ApplyTempStorageLease - 申请临时文件上传许可](../../raw/_short/api-bailian-2023-12-29-applytempstoragelease-23a13524c8ed9f9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applytempstoragelease)



