# flow agent api

Flow Agent API 是百炼平台面向应用（智能体、工作流）及其配套组件的接口集合，分为两类：通过 DashScope 应用网关进行的**应用调用**，以及基于阿里云 OpenAPI（`bailian` 2023-12-29）的**组件类接口**（Prompt 模板、长期记忆、临时文件上传等）。两类接口的 Base URL、鉴权方式与错误结构均不同，接入前需先确认调用的是哪一类。本页汇总接口清单、关键参数与已知限制，细节以各原始文档为准。

## 接口分类与入口

根据 [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md)：

| 类别 | 网关 / Base URL | 鉴权 |
| --- | --- | --- |
| 应用调用 | DashScope 应用网关 | 百炼 API Key（Bearer） |
| 组件类接口（Prompt 模板、长期记忆、其他） | 百炼 OpenAPI `bailian.{regionId}.aliyuncs.com`，路径中带 `{workspaceId}` | AccessKey 签名 `ACS3-HMAC-SHA256` |

> **注意**：[概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md) 中给出的应用调用 Base URL 为 `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，而 [工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-ab48d043a951dcb2.md)、[新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-be3bf785ec80b8bd.md) 与 Responses API 文档实际使用的均为 `https://dashscope.aliyuncs.com/...`。以具体接口页面的 Endpoint 为准。

## 认证

参见 [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md)：

- **应用调用**：请求头 `Authorization: Bearer <your-api-key>`，API Key 在百炼控制台创建，建议通过环境变量 `DASHSCOPE_API_KEY` 注入，不要硬编码。
- **组件类接口**：属于阿里云 OpenAPI，**不支持** `Authorization: Bearer`，必须使用 AccessKey 签名。推荐用阿里云 SDK 或 OpenAPI Explorer 调用，免去手工签名。
- RAM 授权点统一为 `sfm:*` 前缀（如 `sfm:CreatePromptTemplate`、`sfm:GetMemory`），资源类型为「全部资源」，不支持资源级授权。

## 应用调用

### 1. 准备凭证

按 [获取APP ID和Workspace ID](../../raw/application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md)：

- 应用在**默认业务空间**：只需 APP ID（控制台「应用管理」应用卡片上复制）。
- 应用在**子业务空间**：需同时提供 APP ID 与 Workspace ID。
- Workspace ID 可通过控制台右上角图标、业务空间管理页，或百炼 CLI `bl workspace list` 查询；控制台批量查询需主账号或具备 `AliyunBailianFullAccess` / `AliyunBailianControlFullAccess` 的 RAM 子账号。

### 2. DashScope API

新版智能体应用与工作流/旧版智能体应用使用同一 HTTP 入口：

```
POST https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion
```

核心请求参数（详见 [新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-be3bf785ec80b8bd.md) 与 [工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-ab48d043a951dcb2.md)）：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `app_id` | string | 是 | 应用标识；HTTP 调用时放在 URL 中，Java SDK 为 `appId` |
| `prompt` | string | 是 | 用户输入指令；HTTP 调用时置于 `input` 对象内 |
| `session_id` | string | 否 | 云端对话历史标识，传入后自动携带历史，此时必须传 `prompt`；连续 1 小时无请求后失效 |
| `workspace` | string | 否 | 子业务空间应用必填；HTTP 调用时通过 Header `X-DashScope-WorkSpace` 指定 |

Python/Java SDK 已默认配置正确 endpoint，可通过 `base_url` 覆盖。也可在控制台「应用卡片 → 发布 → API 调试」在线调试。

### 3. Responses API（OpenAI 兼容）

便于复用 OpenAI 生态代码，分同步与异步两种：

- **同步**（[同步调用 API 参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/synchronous-call-api-reference.md)）
  - SDK `base_url`：`https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1`
  - HTTP：`POST .../compatible-mode/v1/responses`
  - `input`：string（单轮文本）或消息数组（多轮 / 多模态，支持 System Message 等）。
- **异步**（[异步调用API参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/asynchronous-call-api-reference.md)）
  - `background=true` 提交任务，立即返回任务 ID；随后轮询 `retrieve`，直到状态为 `completed` / `failed` / `cancelled`。
  - 适合报告生成、多步骤工具调用等长耗时任务，避免请求超时。

> **注意**：Responses API 的 `pre_response_id` / `conversation_id` 上下文能力标注为「后续支持」，当前每次请求需自行传入完整对话历史；异步任务不支持 `stream=true`。若需要更完整的功能与更高性能，官方建议改用 DashScope API。

## 组件类接口（bailian 2023-12-29）

所有路径均以 `/{workspaceId}` 开头（支付宝相关接口除外），可在 OpenAPI Explorer 直接调试并生成 SDK 代码。

### Prompt 模板

| 操作 | 方法与路径 | 关键参数 |
| --- | --- | --- |
| CreatePromptTemplate | `POST /{workspaceId}/promptTemplates` | `name`、`content`（必填），返回 `promptTemplateId` |
| GetPromptTemplate | `GET /{workspaceId}/promptTemplates/{promptTemplateId}` | 返回 `content`、`name`、`variables` |
| UpdatePromptTemplate | `PATCH /{workspaceId}/promptTemplates/{promptTemplateId}` | `name`、`content` 均可选，增量更新 |
| DeletePromptTemplate | `DELETE /{workspaceId}/promptTemplates/{promptTemplateId}` | — |
| ListPromptTemplates | `GET /{workspaceId}/promptTemplates` | `name`、`type`（`System`/`Custom`）、`maxResults`、`nextToken` |

模板变量以 `${var}` 形式书写（如 `主题为：${theme}`），读取接口会在 `variables` 中返回变量名列表。[CreatePromptTemplate - 创建Prompt模板](../../raw/_short/api-bailian-2023-12-29-createprompttemplate-5d322a6c80396e15.md) 明确**不支持文生图 Prompt 模板的创建**。

### 长期记忆（旧）

记忆体（Memory）与记忆片段（MemoryNode）两级资源，路径为 `/{workspaceId}/memories[/{memoryId}[/memoryNodes[/{memoryNodeId}]]]`，提供 Create / Get / Update / Delete / List 共 10 个接口（Update 记忆体用 `PUT`，Update 模板用 `PATCH`）。

使用流程见 [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md)：先创建记忆体拿到 `memoryId`，再在调用智能体应用时传入该 `memoryId`，系统会依据对话自动创建记忆片段；也可用 CreateMemoryNode 手动写入。**记忆不会自动生效，必须显式传入 `memoryId`。**

字段约束：

| 字段 | 约束 |
| --- | --- |
| 记忆体 `description` | 1~50 字符，Unicode letter 类字符，可含 `:` `_` `.` `-` |
| 记忆片段 `content` | 1~200 字符，中英文、数字、`_` `-` `.` `:` |
| `maxResults`（ListMemories） | 取值 1~50，默认 10 |

分页统一采用 `nextToken` 令牌机制：首页只传 `maxResults`，后续页回传上次返回的 `nextToken`，为空表示已取完。

> **注意**：该目录标题为「长期记忆（旧）」，属于旧版能力；文档同时说明长期记忆体**不支持通过 API 存储与管理用户画像**，相关操作需在控制台完成。新项目请优先评估控制台/新版长期记忆能力。

### 其他

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| GetAlipayUrl | `GET /openapi/alipay/transfer/url` | 入参 `workspace_id`、`app_id`，返回 `qrUrl` 与 `code` |
| GetAlipayTransferStatus | `GET`/`POST /openapi/alipay/transfer/status` | 入参 `workspace_id`、`code`，`status`：1 成功 / 0 删除 / 2 待打赏 / 3 取消 / 4 退款 / 5 关闭 / 6 失败 / 7 异常 |
| ApplyTempStorageLease | `POST /{WorkspaceId}/datacenter` | 入参 `FileName`（含后缀）、`SizeInBytes`；返回 `TempStorageLeaseId` 与上传用 `Url`/`Method`/`Headers` |

[ApplyTempStorageLease - 申请临时文件上传许可](../../raw/_short/api-bailian-2023-12-29-applytempstoragelease-23a13524c8ed9f9d.md) **仅用于高代码部署场景**，其他场景暂不支持；拿到许可后需自行按返回的 Method/URL/Headers 完成文件上传，后续在应用内通过 `TempStorageLeaseId` 引用该文件。

> **注意**：`CreateMemoryNode` 文档将路径参数 `workspaceId` 标为「可选」，而同组其他记忆接口均标为「必填」。实际调用请始终传入 `workspaceId`。

## 错误处理

按 [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md)，两类接口错误结构不同：

- 应用调用：返回错误码、错误信息与 `request_id`。
- 组件类接口：阿里云 OpenAPI 统一结构，错误信息在 `Code` / `Message` 中。

常见 HTTP 状态码：400 参数缺失或格式错误、401 凭证无效或签名错误、403 无权限、404 资源不存在、429 请求过于频繁、500 服务内部异常。

典型业务错误码：

| 错误码 | HTTP | 含义 |
| --- | --- | --- |
| `PromptTemplate.NameInvalid` / `ContentInvalid` | 400 | 模板名称/内容格式无效 |
| `PromptTemplate.TemplateNotFound` | 404 | 模板不存在 |
| `Memory.DescriptionInvalid` | 400 | 记忆体描述无效 |
| `Memory.MemoryNodeContentInvalid` | 400 | 记忆片段内容无效 |
| `Memory.MemoryIdNotFound` | 404 | memoryId 不存在或无权限 |
| `Memory.MemoryNodeNotFound` | 404 | 记忆片段不存在 |
| `*.InternalError` | 500 | 服务内部异常 |

## 限制与注意事项

1. **地域限制**：DashScope 应用调用（新版智能体、工作流/旧版智能体）与 Responses API 同步/异步文档均标注「仅适用于华北2（北京）地域」。
2. **限流**：长期记忆系列接口要求两次请求间隔 **≥ 1 秒**，否则可能触发限流，需退避重试。
3. **幂等性**：`CreateMemory` **不具备幂等性**，重试可能产生重复记忆体；`GetMemory`、`UpdateMemory`、`DeleteMemory`、`ListMemories` 具备幂等性。
4. **不可逆操作**：`DeleteMemory` 会连同其下所有记忆片段永久删除且无法恢复，调用前确认 `memoryId` 有效。
5. **会话有效期**：`session_id` 在连续 1 小时无请求后失效，长会话需自行兜底重建上下文。
6. **凭证保管**：`memoryId`、`promptTemplateId`、`TempStorageLeaseId` 等资源 ID 需自行持久化，后续所有相关操作都依赖它们。
7. **权限**：RAM 子账号默认只能查看已加入的业务空间；跨空间管理需主账号或相应 FullAccess 策略。

## 来源文档

- [Flow Agent API](../../raw/application-api-reference/flow-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api)
- [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-overview)
- [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-authentication)
- [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-errors)
- [应用调用](../../raw/application-api-reference/flow-agent-api/application-call.md) · [官网](https://help.aliyun.com/zh/model-studio/application-call)
- [获取APP ID和Workspace ID](../../raw/application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md) · [官网](https://help.aliyun.com/zh/model-studio/obtain-the-app-id-and-workspace-id)
- [DashScope API](../../raw/application-api-reference/flow-agent-api/application-call/application-dashscope-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-dashscope-api-reference)
- [Responses API](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-responses-api)
- [同步调用 API 参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/synchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/synchronous-call-api-reference)
- [异步调用API参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/asynchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/asynchronous-call-api-reference)
- [Prompt 模板](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-prompt-engineering.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-prompt-engineering)
- [CreatePromptTemplate - 创建Prompt模板](../../raw/_short/api-bailian-2023-12-29-createprompttemplate-5d322a6c80396e15.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createprompttemplate)
- [GetPromptTemplate - 获取Prompt模板](../../raw/_short/api-bailian-2023-12-29-getprompttemplate-33268b72d11a1cac.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getprompttemplate)
- [工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-ab48d043a951dcb2.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-and-workflow-application-api-reference)
- [新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-be3bf785ec80b8bd.md) · [官网](https://help.aliyun.com/zh/model-studio/new-agent-application-api-reference)
- [UpdatePromptTemplate - 更新Prompt模板](../../raw/_short/api-bailian-2023-12-29-updateprompttemplate-e09e2567b2b8646d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateprompttemplate)
- [DeletePromptTemplate - 删除Prompt模板](../../raw/_short/api-bailian-2023-12-29-deleteprompttemplate-e7dac02713c2120e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteprompttemplate)
- [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-long-term-memory)
- [ListPromptTemplates - 获取Prompt模板列表](../../raw/_short/api-bailian-2023-12-29-listprompttemplates-16aa76e6889fef61.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listprompttemplates)
- [GetMemory - 获取长期记忆体](../../raw/_short/api-bailian-2023-12-29-getmemory-93a2074c0e9ce4e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemory)
- [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememory)
- [UpdateMemory - 更新长期记忆体](../../raw/_short/api-bailian-2023-12-29-updatememory-b92bc2a2bf604c38.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememory)
- [DeleteMemory - 删除长期记忆体](../../raw/_short/api-bailian-2023-12-29-deletememory-2e39ced8c987fad3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememory)
- [ListMemories - 获取长期记忆体列表](../../raw/_short/api-bailian-2023-12-29-listmemories-ca86cf5601eec468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemories)
- [CreateMemoryNode - 创建记忆片段](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememorynode)
- [GetMemoryNode - 获取记忆片段](../../raw/_short/api-bailian-2023-12-29-getmemorynode-c43110862c1879b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemorynode)
- [UpdateMemoryNode - 更新记忆片段](../../raw/_short/api-bailian-2023-12-29-updatememorynode-c71c6bef92b1ecc3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememorynode)
- [DeleteMemoryNode - 删除记忆片段](../../raw/_short/api-bailian-2023-12-29-deletememorynode-21f72ddcbaecd822.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememorynode)
- [其他](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-others.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-others)
- [ListMemoryNodes - 获取记忆片段列表](../../raw/_short/api-bailian-2023-12-29-listmemorynodes-ec6bee0a62fb4cb8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemorynodes)
- [GetAlipayTransferStatus - 查询支付宝打赏状态](../../raw/_short/api-bailian-2023-12-29-getalipaytransferstatus-1e6bc508cb390a4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipaytransferstatus)
- [ApplyTempStorageLease - 申请临时文件上传许可](../../raw/_short/api-bailian-2023-12-29-applytempstoragelease-23a13524c8ed9f9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applytempstoragelease)
- [GetAlipayUrl - 获取支付宝打赏URL](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-others/api-bailian-2023-12-29-getalipayurl.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipayurl)


