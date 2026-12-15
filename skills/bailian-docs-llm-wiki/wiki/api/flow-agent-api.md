# flow agent api

Flow Agent API 是阿里云百炼平台用于调用智能体应用、工作流应用及管理相关组件（如 Prompt 模板、长期记忆）的核心接口集合。它主要包含两类网关：基于 DashScope 的应用调用网关和基于阿里云 OpenAPI 的组件管理网关，两者在鉴权方式、Base URL 及错误处理机制上存在显著差异。开发者需根据具体业务场景选择对应的接口类型进行集成。

## 核心功能与接口分类

Flow Agent API 覆盖以下两大核心领域：

1.  **应用调用**：通过 DashScope 网关调用已发布的智能体或工作流应用。支持同步/异步模式，兼容 OpenAI Responses API 格式。
2.  **组件管理**：通过百炼 OpenAPI 管理 Prompt 模板、长期记忆（旧版）、支付宝打赏状态查询及临时文件上传许可等辅助功能。

详细的功能列表与入口可参考 [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md)。

## 认证与鉴权

由于涉及两类不同的网关，鉴权方式必须严格区分，混用会导致 `401` 或 `403` 错误。

### 1. 应用调用接口 (DashScope)
*   **鉴权方式**：使用阿里云百炼 API Key。
*   **Header 设置**：
    ```text
    Authorization: Bearer <your-api-key>
    ```
*   **适用场景**：调用 `/api/v1/apps/...` 或 `/api/v2/apps/agent/...` 路径下的接口。

### 2. 组件类接口 (OpenAPI)
*   **鉴权方式**：采用阿里云 AccessKey 签名 (`ACS3-HMAC-SHA256`)。
*   **注意**：**不支持** `Authorization: Bearer` 方式。
*   **推荐做法**：使用阿里云 SDK 或 [OpenAPI Explorer](https://api.aliyun.com/) 发起调用，以自动处理签名计算。
*   **适用场景**：Prompt 模板 CRUD、长期记忆管理等操作。

更多细节请参阅 [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md)。

## 关键参数与调用方式

### 应用调用 (DashScope API)

调用前需获取 `APP ID` 和 `Workspace ID`（若应用位于子业务空间）。

#### 新版智能体应用 (Agent 2.0)
*   **Endpoint**: `POST https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion`
*   **关键请求参数**:
    *   `prompt` (string, 必填): 用户输入指令。
    *   `session_id` (string, 可选): 历史对话标识。**注意**：该 ID 在连续 1 小时内无请求后自动失效。
    *   `workspace` (string, 可选): 仅当调用子业务空间应用时需传递，或通过 Header `X-DashScope-WorkSpace` 指定。

#### OpenAI 兼容模式 (Responses API)
适用于需要复用 OpenAI 生态工具的场景。
*   **Endpoint**: `POST https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses`
*   **关键请求参数**:
    *   `input` (string/array, 必填): 支持简单字符串或多轮消息数组。
    *   `background` (boolean, 可选): 设为 `true` 时启用异步调用，立即返回任务 ID，避免长耗时任务超时。
*   **限制**: 异步任务暂不支持流式输出 (`stream=true`)。

关于 APP ID 和 Workspace ID 的具体获取方法，请参考 [获取APP ID和Workspace ID](../../raw/application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md)。

### 组件管理 (OpenAPI)

此类接口遵循 RESTful 风格，路径通常包含 `{workspaceId}`。

#### Prompt 模板
支持创建、获取、更新、删除及列出模板。
*   **Create**: `POST /{workspaceId}/promptTemplates`
*   **Update**: `PATCH /{workspaceId}/promptTemplates/{promptTemplateId}`
*   **List**: `GET /{workspaceId}/promptTemplates`
*   **注意**: 目前暂不支持文生图 Prompt 模板的创建。

#### 长期记忆 (Legacy)
用于存储和管理跨会话的用户偏好或事实信息。
*   **Memory 管理**: `POST/GET/PUT/DELETE /{workspaceId}/memories/{memoryId}`
*   **Memory Node 管理**: `POST/GET/PUT/DELETE /{workspaceId}/memories/{memoryId}/memoryNodes/{memoryNodeId}`
*   **限流**: 请确保两次请求间隔至少 1 秒，否则可能触发系统限流。
*   **幂等性**: Get/Update/Delete Memory 接口具有幂等性；Create Memory 不具备幂等性。

## 错误码与注意事项

两类接口的错误响应结构不同，调试时需分别处理。

| 接口类型 | 错误响应特征 | 常见 HTTP 状态码含义 |
| :--- | :--- | :--- |
| **应用调用** | 包含 `code`, `message`, `request_id` | 400(参数错误), 401(凭证无效), 429(限流), 500(服务异常) |
| **组件类** | 遵循阿里云 OpenAPI 统一结构，含 `Code`, `Message` | 同上，但具体错误码如 `PromptTemplate.TemplateNotFound` 需查阅对应文档 |

> **注意**：
> 1. **地域限制**：部分新版智能体应用 API 和 Responses API 文档明确指出仅适用于**华北2（北京）**地域。其他地域调用前请确认 Base URL 是否支持。
> 2. **Session 过期**：DashScope 应用调用中的 `session_id` 有效期仅为 1 小时，长时间未交互需重新建立会话。
> 3. **异步轮询**：使用 Responses API 异步调用时，需通过轮询 `retrieve` 接口检查任务状态，直到状态变为 `completed`、`failed` 或 `cancelled`。

完整的错误码定义及排查指南见 [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md)。

## 来源文档

- [Flow Agent API](../../raw/application-api-reference/flow-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api)
- [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-overview)
- [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-errors)
- [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-authentication)
- [应用调用](../../raw/application-api-reference/flow-agent-api/application-call.md) · [官网](https://help.aliyun.com/zh/model-studio/application-call)
- [新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-be3bf785ec80b8bd.md) · [官网](https://help.aliyun.com/zh/model-studio/new-agent-application-api-reference)
- [获取APP ID和Workspace ID](../../raw/application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md) · [官网](https://help.aliyun.com/zh/model-studio/obtain-the-app-id-and-workspace-id)
- [DashScope API](../../raw/application-api-reference/flow-agent-api/application-call/application-dashscope-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-dashscope-api-reference)
- [同步调用 API 参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/synchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/synchronous-call-api-reference)
- [异步调用API参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/asynchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/asynchronous-call-api-reference)
- [Prompt 模板](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-prompt-engineering.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-prompt-engineering)
- [Responses API](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-responses-api)
- [工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-ab48d043a951dcb2.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-and-workflow-application-api-reference)
- [UpdatePromptTemplate - 更新Prompt模板](../../raw/_short/api-bailian-2023-12-29-updateprompttemplate-e09e2567b2b8646d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateprompttemplate)
- [DeletePromptTemplate - 删除Prompt模板](../../raw/_short/api-bailian-2023-12-29-deleteprompttemplate-e7dac02713c2120e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteprompttemplate)
- [ListPromptTemplates - 获取Prompt模板列表](../../raw/_short/api-bailian-2023-12-29-listprompttemplates-16aa76e6889fef61.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listprompttemplates)
- [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-long-term-memory)
- [GetPromptTemplate - 获取Prompt模板](../../raw/_short/api-bailian-2023-12-29-getprompttemplate-33268b72d11a1cac.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getprompttemplate)
- [GetMemory - 获取长期记忆体](../../raw/_short/api-bailian-2023-12-29-getmemory-93a2074c0e9ce4e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemory)
- [CreatePromptTemplate - 创建Prompt模板](../../raw/_short/api-bailian-2023-12-29-createprompttemplate-5d322a6c80396e15.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createprompttemplate)
- [UpdateMemory - 更新长期记忆体](../../raw/_short/api-bailian-2023-12-29-updatememory-b92bc2a2bf604c38.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememory)
- [DeleteMemory - 删除长期记忆体](../../raw/_short/api-bailian-2023-12-29-deletememory-2e39ced8c987fad3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememory)
- [ListMemories - 获取长期记忆体列表](../../raw/_short/api-bailian-2023-12-29-listmemories-ca86cf5601eec468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemories)
- [CreateMemoryNode - 创建记忆片段](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememorynode)
- [UpdateMemoryNode - 更新记忆片段](../../raw/_short/api-bailian-2023-12-29-updatememorynode-c71c6bef92b1ecc3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememorynode)
- [GetMemoryNode - 获取记忆片段](../../raw/_short/api-bailian-2023-12-29-getmemorynode-c43110862c1879b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemorynode)
- [DeleteMemoryNode - 删除记忆片段](../../raw/_short/api-bailian-2023-12-29-deletememorynode-21f72ddcbaecd822.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememorynode)
- [其他](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-others.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-others)
- [ListMemoryNodes - 获取记忆片段列表](../../raw/_short/api-bailian-2023-12-29-listmemorynodes-ec6bee0a62fb4cb8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemorynodes)
- [GetAlipayTransferStatus - 查询支付宝打赏状态](../../raw/_short/api-bailian-2023-12-29-getalipaytransferstatus-1e6bc508cb390a4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipaytransferstatus)
- [GetAlipayUrl - 获取支付宝打赏URL](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-others/api-bailian-2023-12-29-getalipayurl.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipayurl)
- [ApplyTempStorageLease - 申请临时文件上传许可](../../raw/_short/api-bailian-2023-12-29-applytempstoragelease-23a13524c8ed9f9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applytempstoragelease)
- [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememory)


