# flow agent api

Flow Agent API 是阿里云百炼平台用于调用智能体应用、工作流以及管理 Prompt 模板和[长期记忆](../concepts/long-term-memory.md)的核心接口集合。它主要包含两类接口：通过 DashScope 网关调用的**应用调用接口**，以及通过阿里云 OpenAPI 调用的**组件类接口**。开发者需根据具体场景选择对应的鉴权方式和 Base URL。

## 核心功能与分类

Flow Agent API 覆盖以下两大领域，两者的鉴权机制和 Endpoint 完全不同：

1.  **应用调用 (Application Invocation)**
    *   **用途**：调用已发布的智能体应用（Agent）和工作流应用（Workflow）。
    *   **协议支持**：同时支持 DashScope 原生 API 和 OpenAI 兼容的 Responses API。
    *   **参考文档**：[概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md)

2.  **组件类接口 (Component APIs)**
    *   **Prompt 模板**：提供创建、获取、更新、删除和列表查询 Prompt 模板的能力。
    *   **[长期记忆](../concepts/long-term-memory.md) (Legacy)**：管理[长期记忆](../concepts/long-term-memory.md)体（Memory）及其节点（MemoryNode），用于存储对话中的关键信息以增强上下文能力。
    *   **其他工具**：包括支付宝打赏状态查询、临时文件上传许可申请等辅助功能。
    *   **参考文档**：[认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md)

## 关键参数与使用方式

### 1. 应用调用接口

#### 前置准备
*   **APP ID**：在控制台“应用管理”页面获取。
*   **Workspace ID**：若应用位于子业务空间或特定地域（如北京、新加坡等），必须提供 Workspace ID。可通过控制台、CLI (`bl workspace list`) 或 OpenAPI 查询。详见 [获取APP ID和Workspace ID](../../raw/application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md)。

#### 调用方式 A：DashScope API (推荐用于复杂控制)
*   **Endpoint**: `POST https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion`
*   **鉴权**: Header `Authorization: Bearer <your-api-key>`
*   **关键请求参数**:
    *   `prompt` (string, 必填): 用户输入指令。
    *   `session_id` (string, 可选): 历史对话标识。**注意**：该 ID 在连续 1 小时内无请求后自动失效。
    *   `workspace` (string, 可选): 仅当调用子业务空间应用时需在 Header `X-DashScope-WorkSpace` 中指定。

#### 调用方式 B：OpenAI Compatible Responses API
*   **Endpoint**: `POST https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/responses`
*   **鉴权**: Header `Authorization: Bearer <your-api-key>`
*   **同步调用**: 直接返回结果，适用于实时交互。
*   **异步调用**: 设置 `background=true`，立即返回任务 ID，需轮询 `retrieve` 接口获取结果。适用于耗时较长的任务（如生成报告）。
    *   > **注意**：异步任务暂不支持[流式输出](../concepts/streaming-output.md) (`stream=true`)。

### 2. 组件类接口 (Prompt & Memory)

此类接口属于阿里云标准 OpenAPI，**不支持** `Bearer Token` 鉴权，必须使用 AccessKey 签名 (`ACS3-HMAC-SHA256`)。建议使用阿里云 SDK 或 OpenAPI Explorer 进行调用。

#### Prompt 模板管理
*   **Base URL**: `bailian.{regionId}.aliyuncs.com`
*   **路径示例**: `/{workspaceId}/promptTemplates`
*   **操作**:
    *   `CreatePromptTemplate`: POST，传入 `name` 和 `content`。
    *   `GetPromptTemplate`: GET，基于 `promptTemplateId` 获取详情。
    *   `ListPromptTemplates`: GET，支持按名称搜索和分页 (`maxResults`, `nextToken`)。

#### 长期记忆管理 (旧版)
*   **概念**: 先创建 `Memory` (记忆体)，再在其中创建 `MemoryNode` (记忆片段)。
*   **流程**:
    1.  调用 `CreateMemory` 获取 `memoryId`。
    2.  调用 `CreateMemoryNode` 存入具体信息（如“用户喜欢西红柿炒鸡蛋”）。
    3.  在调用智能体应用时，传入 `memoryId` 以引用这些记忆。
*   **限流**: 两次请求间隔至少 1 秒，否则可能触发限流。

## 限制与注意事项

1.  **地域限制**：
    *   DashScope API 和 Responses API 的部分高级特性（如新版智能体应用 API）**仅适用于华北2（北京）地域**。其他地域请确认 Base URL 是否包含正确的 Region ID。
    *   组件类接口需根据实际开通的地域配置 `{regionId}`。

2.  **Session 有效期**：
    *   在使用 DashScope API 进行多轮对话时，`session_id` 仅在连续 1 小时内有活动请求时有效。超时后需重新开启会话或手动传递完整历史消息。

3.  **鉴权混淆风险**：
    *   切勿将应用调用接口的 `Bearer Token` 用于 Prompt 模板或长期记忆接口，反之亦然。组件类接口必须走阿里云 OpenAPI 签名流程。

4.  **错误处理**：
    *   **应用调用接口**：错误响应中包含 `request_id`，便于排查。常见 HTTP 状态码：400 (参数错误), 401 (凭证无效), 429 (限流)。
    *   **组件类接口**：遵循阿里云统一结构，错误信息在 `Code` 和 `Message` 字段中。例如 `PromptTemplate.TemplateNotFound` (404)。

5.  **幂等性**：
    *   `CreateMemory` 不具备幂等性，重复调用会创建多个记忆体。
    *   `GetMemory`, `UpdateMemory`, `DeleteMemory` 具有幂等性。

## 来源文档

- [Flow Agent API](../../raw/application-api-reference/flow-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api)
- [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-authentication)
- [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-overview)
- [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-errors)
- [应用调用](../../raw/application-api-reference/flow-agent-api/application-call.md) · [官网](https://help.aliyun.com/zh/model-studio/application-call)
- [获取APP ID和Workspace ID](../../raw/application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md) · [官网](https://help.aliyun.com/zh/model-studio/obtain-the-app-id-and-workspace-id)
- [新版智能体应用 API 参考](../../raw/_short/new-agent-application-api-reference-be3bf785ec80b8bd.md) · [官网](https://help.aliyun.com/zh/model-studio/new-agent-application-api-reference)
- [DashScope API](../../raw/application-api-reference/flow-agent-api/application-call/application-dashscope-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-dashscope-api-reference)
- [Responses API](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-responses-api)
- [同步调用 API 参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/synchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/synchronous-call-api-reference)
- [异步调用API参考](../../raw/application-api-reference/flow-agent-api/application-call/openai-responses-api/asynchronous-call-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/asynchronous-call-api-reference)
- [工作流与旧版智能体应用 API](../../raw/_short/agent-and-workflow-application-api-reference-ab48d043a951dcb2.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-and-workflow-application-api-reference)
- [Prompt 模板](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-prompt-engineering.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-prompt-engineering)
- [GetPromptTemplate - 获取Prompt模板](../../raw/_short/api-bailian-2023-12-29-getprompttemplate-33268b72d11a1cac.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getprompttemplate)
- [CreatePromptTemplate - 创建Prompt模板](../../raw/_short/api-bailian-2023-12-29-createprompttemplate-5d322a6c80396e15.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createprompttemplate)
- [ListPromptTemplates - 获取Prompt模板列表](../../raw/_short/api-bailian-2023-12-29-listprompttemplates-16aa76e6889fef61.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listprompttemplates)
- [UpdatePromptTemplate - 更新Prompt模板](../../raw/_short/api-bailian-2023-12-29-updateprompttemplate-e09e2567b2b8646d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateprompttemplate)
- [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememory)
- [GetMemory - 获取长期记忆体](../../raw/_short/api-bailian-2023-12-29-getmemory-93a2074c0e9ce4e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemory)
- [UpdateMemory - 更新长期记忆体](../../raw/_short/api-bailian-2023-12-29-updatememory-b92bc2a2bf604c38.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememory)
- [DeleteMemory - 删除长期记忆体](../../raw/_short/api-bailian-2023-12-29-deletememory-2e39ced8c987fad3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememory)
- [ListMemories - 获取长期记忆体列表](../../raw/_short/api-bailian-2023-12-29-listmemories-ca86cf5601eec468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemories)
- [CreateMemoryNode - 创建记忆片段](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememorynode)
- [GetMemoryNode - 获取记忆片段](../../raw/_short/api-bailian-2023-12-29-getmemorynode-c43110862c1879b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemorynode)
- [UpdateMemoryNode - 更新记忆片段](../../raw/_short/api-bailian-2023-12-29-updatememorynode-c71c6bef92b1ecc3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememorynode)
- [DeleteMemoryNode - 删除记忆片段](../../raw/_short/api-bailian-2023-12-29-deletememorynode-21f72ddcbaecd822.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememorynode)
- [ListMemoryNodes - 获取记忆片段列表](../../raw/_short/api-bailian-2023-12-29-listmemorynodes-ec6bee0a62fb4cb8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemorynodes)
- [其他](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-others.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-others)
- [GetAlipayTransferStatus - 查询支付宝打赏状态](../../raw/_short/api-bailian-2023-12-29-getalipaytransferstatus-1e6bc508cb390a4f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipaytransferstatus)
- [GetAlipayUrl - 获取支付宝打赏URL](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-others/api-bailian-2023-12-29-getalipayurl.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipayurl)
- [ApplyTempStorageLease - 申请临时文件上传许可](../../raw/_short/api-bailian-2023-12-29-applytempstoragelease-23a13524c8ed9f9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applytempstoragelease)
- [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-long-term-memory)
- [DeletePromptTemplate - 删除Prompt模板](../../raw/_short/api-bailian-2023-12-29-deleteprompttemplate-e7dac02713c2120e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteprompttemplate)


