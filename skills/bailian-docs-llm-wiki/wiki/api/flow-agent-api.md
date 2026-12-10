# flow agent api

Flow Agent API 是阿里云百炼平台面向应用调用与组件管理的接口集合，覆盖智能体应用（含新版 Agent 2.0）、工作流应用的运行时调用，以及 Prompt 模板、长期记忆等资源的 CRUD 管理。它由两套网关组成：DashScope 应用网关负责应用调用，百炼 OpenAPI 负责组件类接口，两者鉴权方式不同。本文汇总各接口的入口、关键参数与使用约束，便于开发者快速选型和集成。

## 接口分类与入口

根据 [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md)，Flow Agent API 分为两类：

| 类别 | 用途 | Base URL / Endpoint |
| --- | --- | --- |
| 应用调用 | 调用已发布的智能体应用、工作流应用 | `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`（应用网关）；实际请求走 DashScope endpoint |
| 组件类接口 | Prompt 模板、长期记忆（旧）、其他辅助能力 | `bailian.{regionId}.aliyuncs.com`，按工作空间路径调用 |

> **注意**：概览文档给出的应用网关 Base URL 为 `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，而各应用调用参考页（如 [新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-be3bf785ec80b8bd.md)）实际使用的 HTTP 地址为 `https://dashscope.aliyuncs.com/api/v1/apps/APP_ID/completion`。集成时请以具体接口页面的 endpoint 为准。

## 认证

两类接口鉴权方式不同，详见 [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md)：

- **应用调用接口**：使用百炼 API Key，请求头携带 `Authorization: Bearer <your-api-key>`。API Key 在控制台密钥管理中创建。
- **组件类接口**：属于阿里云 OpenAPI，采用 AccessKey 签名（`ACS3-HMAC-SHA256`），**不支持** `Authorization: Bearer`。推荐使用阿里云 SDK 或 OpenAPI Explorer 免去手动计算签名。

## 应用调用

### 前置准备

1. 在应用管理创建应用并获取 APP ID。
2. 获取 API Key 并配置到环境变量。
3. （可选）安装对应语言的 DashScope SDK 或 OpenAI SDK。

APP ID 与 Workspace ID 的获取方式见 [获取APP ID和Workspace ID](../../raw/application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md)：默认业务空间的应用仅需 APP ID；子业务空间的应用需同时提供 Workspace ID。

### 三种调用协议

| 协议 | 适用场景 | Endpoint |
| --- | --- | --- |
| DashScope API | 功能最全、性能更高 | `POST https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion` |
| Responses API（同步） | 复用 OpenAI 代码库、实时交互 | `POST .../api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses` |
| Responses API（异步） | 耗时任务，先提交后查询 | 同上，请求中设置 `background=true` |

DashScope API 又分为新版智能体应用与工作流/旧版智能体应用两套参考，输入输出结构基本一致。Responses API 兼容 OpenAI SDK，`base_url` 配置为 `https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1`。

### 关键参数（DashScope API）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `app_id` | string | 是 | 应用标识；HTTP 调用时放入 URL 替换 `APP_ID` |
| `prompt` | string | 是 | 用户输入指令；HTTP 调用时放入 `input` 对象 |
| `session_id` | string | 否 | 历史对话标识，传入后自动携带云端对话历史，此时必须传 `prompt`；连续 1 小时无请求后失效 |
| `workspace` | string | 否 | 子业务空间应用需传；HTTP 调用时通过 Header `X-DashScope-WorkSpace` 指定 |

Java SDK 中对应字段为 `appId`、`setSessionId` 等驼峰命名。

### 关键参数（Responses API）

- `input`：string 或消息数组。简单字符串用于单轮文本；消息数组用于多轮对话或多媒体输入，支持 System / User 等消息类型。
- `background`：设为 `true` 发起异步任务，立即返回任务 ID，再通过 `retrieve` 轮询状态（`completed` / `failed` / `cancelled`）。

> **注意**：Responses API 基于 `pre_response_id` 或 `conversation_id` 的上下文能力尚未支持，目前每次请求需传递完整对话历史（见 [同步调用 API 参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/synchronous-call-api-reference.md)）。此外，异步任务暂不支持流式输出（`stream=true`）。

## 组件类接口

所有组件类接口均以 `/{workspaceId}/...` 为路径前缀，遵循阿里云 OpenAPI 统一响应结构。

### Prompt 模板

对 Prompt 模板进行全生命周期管理，接口列表见 [Prompt 模板](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-prompt-engineering.md)。

| 操作 | 方法与路径 |
| --- | --- |
| CreatePromptTemplate | `POST /{workspaceId}/promptTemplates` |
| GetPromptTemplate | `GET /{workspaceId}/promptTemplates/{promptTemplateId}` |
| UpdatePromptTemplate | `PATCH /{workspaceId}/promptTemplates/{promptTemplateId}`（增量更新） |
| DeletePromptTemplate | `DELETE /{workspaceId}/promptTemplates/{promptTemplateId}` |
| ListPromptTemplates | `GET /{workspaceId}/promptTemplates` |

关键参数：`name`（模板名称）、`content`（模板内容，变量以 `${var}` 形式书写，如 `${theme}`）。列表接口支持 `type`（`System` 系统预置 / `Custom` 自定义）、`name` 关键字搜索及 `maxResults` + `nextToken` 分页。

> **注意**：CreatePromptTemplate 暂不支持文生图 Prompt 模板的创建。

### 长期记忆（旧）

用于存储对话中的特定信息（记忆片段 MemoryNode），供智能体在后续对话中引用。资源层级为「长期记忆体 Memory → 记忆片段 MemoryNode」，接口见 [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md)。

- **Memory**：Create / Get / Update / Delete / List，路径 `/{workspaceId}/memories[/{memoryId}]`。`description` 长度 1~50 字符。
- **MemoryNode**：Create / Get / Update / Delete / List，路径 `/{workspaceId}/memories/{memoryId}/memoryNodes[/{memoryNodeId}]`。`content` 长度 1~200 字符。

使用流程：先调用 CreateMemory 获取 `memoryId`，再在调用智能体应用时传入该 `memoryId`，系统会依据对话自动创建记忆片段；也可通过 CreateMemoryNode 手动创建。

> **注意**：该模块标注为「旧」，且长期记忆体尚不支持通过 API 存储与管理用户画像，相关操作需在控制台完成。DeleteMemory 为不可逆操作，会连同其下所有记忆片段一并删除。除 CreateMemory 外多数接口具备幂等性。

### 其他接口

见 [其他](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-others.md)：

- **GetAlipayUrl / GetAlipayTransferStatus**：获取应用支付宝打赏链接、查询打赏状态。
- **ApplyTempStorageLease**：申请临时文件上传许可，返回授权 URL 与 HTTP 参数，需自行完成上传。**仅用于高代码部署场景**，其他场景暂不支持。

## 错误处理

两类接口错误响应遵循各自网关约定，详见 [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md)：

- 应用调用接口：返回错误码、错误信息及 `request_id`。
- 组件类接口：在 `Code` 与 `Message` 字段返回错误信息。

常见 HTTP 状态码：

| 状态码 | 含义 |
| --- | --- |
| 400 | 参数缺失或格式错误 |
| 401 | 凭证无效或签名错误 |
| 403 | 无操作权限 |
| 404 | 资源不存在 |
| 429 | 请求过于频繁 |
| 500 | 服务内部异常 |

组件类接口另有业务错误码，如 `PromptTemplate.TemplateNotFound`、`Memory.MemoryIdNotFound`、`Memory.MemoryNodeContentInvalid` 等。

## 限制与注意事项

- **地域限制**：新版智能体、工作流/旧版智能体的 DashScope API 及 Responses API 同步/异步调用文档均明确**仅适用于华北2（北京）地域**。
- **限流**：长期记忆相关接口要求两次请求间隔至少 1 秒，否则可能触发限流，遇限流请稍后重试。
- **会话有效期**：`session_id` 在连续 1 小时无请求后自动失效。
- **分页**：ListMemories 的 `maxResults` 取值范围 1~50，默认 10；分页统一使用 `nextToken`，为空表示结果已全部返回。
- **权限**：查询全部业务空间需主账号或授予 `AliyunBailianFullAccess` / `AliyunBailianControlFullAccess` 的 RAM 子账号；RAM 子账号默认只能查看已加入的业务空间。

## 来源文档

- [Flow Agent API](../../raw/application-api-reference/flow-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api)
- [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-overview)
- [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-authentication)
- [应用调用](../../raw/application-api-reference/flow-agent-api/application-call.md) · [官网](https://help.aliyun.com/zh/model-studio/application-call)
- [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-errors)
- [DashScope API](../../raw/application-api-reference/flow-agent-api/application-call/application-dashscope-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-dashscope-api-reference)
- [新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-be3bf785ec80b8bd.md) · [官网](https://help.aliyun.com/zh/model-studio/new-agent-application-api-reference)
- [工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-ab48d043a951dcb2.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-and-workflow-application-api-reference)
- [Responses API](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-responses-api)
- [同步调用 API 参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/synchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/synchronous-call-api-reference)
- [异步调用API参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/asynchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/asynchronous-call-api-reference)
- [CreatePromptTemplate - 创建Prompt模板](../../raw/_short/api-bailian-2023-12-29-createprompttemplate-5d322a6c80396e15.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createprompttemplate)
- [GetPromptTemplate - 获取Prompt模板](../../raw/_short/api-bailian-2023-12-29-getprompttemplate-33268b72d11a1cac.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getprompttemplate)
- [UpdatePromptTemplate - 更新Prompt模板](../../raw/_short/api-bailian-2023-12-29-updateprompttemplate-e09e2567b2b8646d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateprompttemplate)
- [DeletePromptTemplate - 删除Prompt模板](../../raw/_short/api-bailian-2023-12-29-deleteprompttemplate-e7dac02713c2120e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteprompttemplate)
- [ListPromptTemplates - 获取Prompt模板列表](../../raw/_short/api-bailian-2023-12-29-listprompttemplates-16aa76e6889fef61.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listprompttemplates)
- [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-long-term-memory)
- [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememory)
- [GetMemory - 获取长期记忆体](../../raw/_short/api-bailian-2023-12-29-getmemory-93a2074c0e9ce4e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemory)
- [Prompt 模板](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-prompt-engineering.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-prompt-engineering)
- [UpdateMemory - 更新长期记忆体](../../raw/_short/api-bailian-2023-12-29-updatememory-b92bc2a2bf604c38.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememory)
- [DeleteMemory - 删除长期记忆体](../../raw/_short/api-bailian-2023-12-29-deletememory-2e39ced8c987fad3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememory)
- [ListMemories - 获取长期记忆体列表](../../raw/_short/api-bailian-2023-12-29-listmemories-ca86cf5601eec468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemories)
- [CreateMemoryNode - 创建记忆片段](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememorynode)
- [GetMemoryNode - 获取记忆片段](../../raw/_short/api-bailian-2023-12-29-getmemorynode-c43110862c1879b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemorynode)
- [DeleteMemoryNode - 删除记忆片段](../../raw/_short/api-bailian-2023-12-29-deletememorynode-21f72ddcbaecd822.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememorynode)
- [ListMemoryNodes - 获取记忆片段列表](../../raw/_short/api-bailian-2023-12-29-listmemorynodes-ec6bee0a62fb4cb8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemorynodes)
- [其他](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-others.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-others)
- [GetAlipayTransferStatus - 查询支付宝打赏状态](../../raw/_short/api-bailian-2023-12-29-getalipaytransferstatus-1e6bc508cb390a4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipaytransferstatus)
- [GetAlipayUrl - 获取支付宝打赏URL](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-others/api-bailian-2023-12-29-getalipayurl.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipayurl)
- [ApplyTempStorageLease - 申请临时文件上传许可](../../raw/_short/api-bailian-2023-12-29-applytempstoragelease-23a13524c8ed9f9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applytempstoragelease)
- [UpdateMemoryNode - 更新记忆片段](../../raw/_short/api-bailian-2023-12-29-updatememorynode-c71c6bef92b1ecc3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememorynode)
- [获取APP ID和Workspace ID](../../raw/application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md) · [官网](https://help.aliyun.com/zh/model-studio/obtain-the-app-id-and-workspace-id)


