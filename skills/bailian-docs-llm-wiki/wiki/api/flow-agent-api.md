# flow agent api

Flow Agent API 是百炼平台面向应用（智能体、工作流）的调用与配套组件接口集合，分为两类：通过 DashScope 应用网关进行的**应用调用**，以及基于阿里云 OpenAPI（`bailian/2023-12-29`）的**组件类接口**（Prompt 模板、长期记忆、其他）。两类接口的域名、鉴权方式和错误结构均不同，接入前需先确认目标接口属于哪一类。本页汇总接入路径、关键参数与已知限制，细节以各原始接口文档为准。

## 接口分类与鉴权

| 类别 | 网关 / 域名 | 鉴权方式 | 错误结构 |
| --- | --- | --- | --- |
| 应用调用 | DashScope 应用网关 | 百炼 API Key：`Authorization: Bearer <api-key>` | 错误码 + 错误信息 + `request_id` |
| 组件类接口 | 百炼 OpenAPI `bailian.{regionId}.aliyuncs.com` | AccessKey 签名 `ACS3-HMAC-SHA256` | 阿里云统一结构，`Code` / `Message` |

组件类接口**不支持** `Authorization: Bearer`，建议使用阿里云 SDK 或 OpenAPI Explorer 生成签名，详见 [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md) 与 [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md)。

> **注意**：[概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md) 中给出的应用调用 Base URL 为 `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，而各应用调用参考页（DashScope API / Responses API）实际使用的是 `https://dashscope.aliyuncs.com/...`。以具体接口页的地址为准，`maas` 域名形式请在使用前验证。

## 应用调用

### 前置准备

1. 在控制台「应用管理」创建应用并复制 **APP ID**。
2. 获取 API Key 并配置到环境变量（如 `DASHSCOPE_API_KEY`）。
3. 确认业务空间：应用在**默认业务空间**只需 APP ID；在**子业务空间**需同时提供 Workspace ID。Workspace ID 可通过控制台业务空间管理页、百炼 CLI（`bl workspace list`）或 OpenAPI 查询，参见 [获取APP ID和Workspace ID](../../raw/application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md)。控制台查询全部业务空间需主账号或具备 `AliyunBailianFullAccess` / `AliyunBailianControlFullAccess` 的 RAM 子账号。
4. 可选：安装 DashScope SDK（Python/Java）或 OpenAI Python SDK。

控制台「应用卡片 → 发布 → API 调试」可在线调试。

### DashScope API

```
POST https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion
```

分为两套参数文档：[新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-be3bf785ec80b8bd.md)（Agent 2.0）与 [工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-ab48d043a951dcb2.md)。两者请求地址一致，核心参数如下：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `app_id` | string | 是 | 应用 ID。HTTP 调用时放在 URL 中替换 `APP_ID`；Java SDK 为 `appId` |
| `prompt` | string | 是 | 用户输入指令。HTTP 调用时放入 `input` 对象 |
| `session_id` | string | 否 | 云端对话历史标识，传入后自动携带历史，此时必须传 `prompt`；连续 1 小时无请求后失效。HTTP 放入 `input`；Java SDK 为 `setSessionId` |
| `workspace` | string | 否 | 子业务空间应用必传。HTTP 调用通过 Header `X-DashScope-WorkSpace` 指定 |
| `memory_id` | string | 否 | 长期记忆体 ID，传入后应用可引用记忆片段（见下文长期记忆接口） |

SDK 默认已配置正确 endpoint，可通过 `base_url` 自定义。功能覆盖与性能上，DashScope API 优于 OpenAI 兼容模式。

### Responses API（OpenAI 兼容）

```
# SDK base_url
https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1
# HTTP
POST https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses
```

- **同步调用**：适合实时交互，可直接复用 OpenAI 代码与生态工具，见 [同步调用 API 参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/synchronous-call-api-reference.md)。
- **异步调用**：请求中设置 `background=true`，立即返回任务 ID，再通过 `retrieve` 轮询，状态为 `completed` / `failed` / `cancelled` 时结束，见 [异步调用API参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/asynchronous-call-api-reference.md)。适合报告生成、多步工具调用等耗时任务。

关键参数：`input` 支持字符串（单轮文本）或消息数组（多轮 / 多模态，含 System Message 等）。

```python
client = AsyncOpenAI(api_key=os.getenv("DASHSCOPE_API_KEY"),
                     base_url=f"https://dashscope.aliyuncs.com/api/v2/apps/agent/{app_id}/compatible-mode/v1/")
resp = await client.responses.create(input="...", background=True)
task_id = resp.id  # 之后轮询 client.responses.retrieve(task_id)
```

> **注意**：Responses API 目前**不支持**基于 `pre_response_id` / `conversation_id` 的服务端上下文，需每次请求传入完整对话历史；异步任务不支持 `stream=true`。需要会话托管请改用 DashScope API 的 `session_id`。

## 组件类接口（百炼 OpenAPI）

所有接口按业务空间路径调用，路径参数 `workspaceId`（形如 `llm-xxxxxxxxxxxx`）必填；RAM 授权 Action 前缀为 `sfm:`，资源类型为「全部资源」，不支持资源级授权。

### Prompt 模板

| 操作 | 方法与路径 |
| --- | --- |
| CreatePromptTemplate | `POST /{workspaceId}/promptTemplates` |
| GetPromptTemplate | `GET /{workspaceId}/promptTemplates/{promptTemplateId}` |
| UpdatePromptTemplate | `PATCH /{workspaceId}/promptTemplates/{promptTemplateId}`（增量更新） |
| DeletePromptTemplate | `DELETE /{workspaceId}/promptTemplates/{promptTemplateId}` |
| ListPromptTemplates | `GET /{workspaceId}/promptTemplates` |

- 创建时 `name`、`content` 必填；更新时二者均可选。模板变量以 `${var}` 形式书写，响应中的 `variables` 返回解析出的变量列表。
- 列表查询参数：`name`（名称关键字）、`type`（`System` 系统预置 / `Custom` 自定义）、`maxResults`、`nextToken`；响应含 `totalCount` 与 `nextToken`。
- 创建接口**不支持文生图 Prompt 模板**，详见 [CreatePromptTemplate - 创建Prompt模板](../../raw/_short/api-bailian-2023-12-29-createprompttemplate-5d322a6c80396e15.md)。

### 长期记忆（旧）

两级资源：长期记忆体（Memory）→ 记忆片段（MemoryNode）。

| 操作 | 方法与路径 |
| --- | --- |
| CreateMemory | `POST /{workspaceId}/memories` |
| GetMemory / UpdateMemory / DeleteMemory | `GET` / `PUT` / `DELETE /{workspaceId}/memories/{memoryId}` |
| ListMemories | `GET /{workspaceId}/memories` |
| CreateMemoryNode | `POST /{workspaceId}/memories/{memoryId}/memoryNodes` |
| GetMemoryNode / UpdateMemoryNode / DeleteMemoryNode | `GET` / `PUT` / `DELETE /{workspaceId}/memories/{memoryId}/memoryNodes/{memoryNodeId}` |
| ListMemoryNodes | `GET /{workspaceId}/memories/{memoryId}/memoryNodes` |

关键参数与约束：

- `description`（Memory）：1~50 字符，支持中英文数字及 `:` `_` `.` `-`。
- `content`（MemoryNode）：1~200 字符，支持中英文数字及 `_` `-` `.` `:`。
- 分页：`maxResults`（ListMemories 取值 1~50，默认 10）+ `nextToken`；`nextToken` 为空表示已取完。
- 使用流程：先 CreateMemory 拿到 `memoryId` → 调用应用时传入该 `memoryId`，系统会依据对话自动创建 MemoryNode，也可用 CreateMemoryNode 手动写入。参见 [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md)。
- 幂等性：CreateMemory **不具备**幂等性；Get/Update/Delete/List 类接口具备幂等性。
- DeleteMemory 不可逆，会连同其下所有 MemoryNode 一并删除。

> **注意**：该目录已标注为「旧」版长期记忆，且不支持通过 API 存储与管理用户画像（需在控制台操作）。新项目请确认是否有替代接口，避免依赖旧版能力。另外 [CreateMemoryNode](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md) 将 `workspaceId` 标为「可选」，与同组其他接口的「必填」不一致；由于它出现在 URL 路径中，实际调用必须提供。

### 其他

| 接口 | 方法与路径 | 用途 |
| --- | --- | --- |
| GetAlipayUrl | `GET /openapi/alipay/transfer/url` | 获取应用打赏链接，返回 `qrUrl` 与 `code` |
| GetAlipayTransferStatus | `GET/POST /openapi/alipay/transfer/status` | 用上一步的 `code` 回查打赏状态（1 成功 / 2 待打赏 / 3 取消 / 4 退款 / 6 失败 等） |
| ApplyTempStorageLease | `POST /{WorkspaceId}/datacenter` | 申请临时文件上传许可，入参 `FileName`（含后缀）、`SizeInBytes` |

ApplyTempStorageLease 返回 `TempStorageLeaseId` 及上传参数（`Url`、`Method`、`Headers`），**上传动作需调用方自行完成**；该接口仅用于高代码部署场景，其他场景暂不支持，见 [ApplyTempStorageLease - 申请临时文件上传许可](../../raw/_short/api-bailian-2023-12-29-applytempstoragelease-23a13524c8ed9f9d.md)。

## 错误处理

通用 HTTP 状态码：400 参数缺失/格式错误、401 凭证无效或签名错误、403 无权限、404 资源不存在、429 请求过频、500 服务内部异常（见 [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md)）。

组件类接口常见业务错误码：

| 错误码 | HTTP | 含义 |
| --- | --- | --- |
| `PromptTemplate.NameInvalid` / `ContentInvalid` | 400 | 模板名称/内容格式无效 |
| `PromptTemplate.TemplateNotFound` | 404 | 模板不存在 |
| `Memory.DescriptionInvalid` | 400 | 记忆体描述无效 |
| `Memory.MemoryNodeContentInvalid` | 400 | 记忆片段内容无效 |
| `Memory.MemoryIdNotFound` | 404 | memoryId 不存在或无权限 |
| `Memory.MemoryNodeNotFound` | 404 | 记忆片段不存在 |
| `*.InternalError` | 500 | 服务内部异常 |

应用调用接口的错误码以各接口页说明为准，排查问题时请保留 `request_id` / `requestId`。

## 限制与注意事项

- **地域**：新版智能体应用 API、工作流与旧版智能体应用 API、Responses API（同步/异步）均标注**仅适用于华北2（北京）**。
- **会话有效期**：`session_id` 连续 1 小时无请求即失效，长会话需自行维护历史或重建会话。
- **限流**：长期记忆类接口要求两次请求间隔至少 1 秒，否则可能触发限流；批量写入需自行做节流与重试。
- **异步任务**：不支持流式输出；需轮询任务状态，建议设置轮询间隔（示例为 2 秒）与超时上限。
- **权限**：RAM 子账号默认只能查看已加入的业务空间；组件类接口需在 RAM 策略中授予对应 `sfm:*` Action。
- **凭证安全**：API Key 建议通过环境变量注入，不要硬编码；组件类接口使用 AccessKey 签名，优先用官方 SDK。

## 来源文档

- [Flow Agent API](../../raw/application-api-reference/flow-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api)
- [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-overview)
- [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-authentication)
- [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-errors)
- [应用调用](../../raw/application-api-reference/flow-agent-api/application-call.md) · [官网](https://help.aliyun.com/zh/model-studio/application-call)
- [获取APP ID和Workspace ID](../../raw/application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md) · [官网](https://help.aliyun.com/zh/model-studio/obtain-the-app-id-and-workspace-id)
- [DashScope API](../../raw/application-api-reference/flow-agent-api/application-call/application-dashscope-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-dashscope-api-reference)
- [新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-be3bf785ec80b8bd.md) · [官网](https://help.aliyun.com/zh/model-studio/new-agent-application-api-reference)
- [工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-ab48d043a951dcb2.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-and-workflow-application-api-reference)
- [Responses API](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-responses-api)
- [同步调用 API 参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/synchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/synchronous-call-api-reference)
- [异步调用API参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/asynchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/asynchronous-call-api-reference)
- [Prompt 模板](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-prompt-engineering.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-prompt-engineering)
- [CreatePromptTemplate - 创建Prompt模板](../../raw/_short/api-bailian-2023-12-29-createprompttemplate-5d322a6c80396e15.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createprompttemplate)
- [GetPromptTemplate - 获取Prompt模板](../../raw/_short/api-bailian-2023-12-29-getprompttemplate-33268b72d11a1cac.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getprompttemplate)
- [UpdatePromptTemplate - 更新Prompt模板](../../raw/_short/api-bailian-2023-12-29-updateprompttemplate-e09e2567b2b8646d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateprompttemplate)
- [DeletePromptTemplate - 删除Prompt模板](../../raw/_short/api-bailian-2023-12-29-deleteprompttemplate-e7dac02713c2120e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteprompttemplate)
- [ListPromptTemplates - 获取Prompt模板列表](../../raw/_short/api-bailian-2023-12-29-listprompttemplates-16aa76e6889fef61.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listprompttemplates)
- [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-long-term-memory)
- [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememory)
- [UpdateMemory - 更新长期记忆体](../../raw/_short/api-bailian-2023-12-29-updatememory-b92bc2a2bf604c38.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememory)
- [GetMemory - 获取长期记忆体](../../raw/_short/api-bailian-2023-12-29-getmemory-93a2074c0e9ce4e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemory)
- [DeleteMemory - 删除长期记忆体](../../raw/_short/api-bailian-2023-12-29-deletememory-2e39ced8c987fad3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememory)
- [ListMemories - 获取长期记忆体列表](../../raw/_short/api-bailian-2023-12-29-listmemories-ca86cf5601eec468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemories)
- [CreateMemoryNode - 创建记忆片段](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememorynode)
- [GetMemoryNode - 获取记忆片段](../../raw/_short/api-bailian-2023-12-29-getmemorynode-c43110862c1879b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemorynode)
- [UpdateMemoryNode - 更新记忆片段](../../raw/_short/api-bailian-2023-12-29-updatememorynode-c71c6bef92b1ecc3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememorynode)
- [DeleteMemoryNode - 删除记忆片段](../../raw/_short/api-bailian-2023-12-29-deletememorynode-21f72ddcbaecd822.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememorynode)
- [其他](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-others.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-others)
- [ListMemoryNodes - 获取记忆片段列表](../../raw/_short/api-bailian-2023-12-29-listmemorynodes-ec6bee0a62fb4cb8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemorynodes)
- [GetAlipayTransferStatus - 查询支付宝打赏状态](../../raw/_short/api-bailian-2023-12-29-getalipaytransferstatus-1e6bc508cb390a4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipaytransferstatus)
- [GetAlipayUrl - 获取支付宝打赏URL](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-others/api-bailian-2023-12-29-getalipayurl.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipayurl)
- [ApplyTempStorageLease - 申请临时文件上传许可](../../raw/_short/api-bailian-2023-12-29-applytempstoragelease-23a13524c8ed9f9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applytempstoragelease)


