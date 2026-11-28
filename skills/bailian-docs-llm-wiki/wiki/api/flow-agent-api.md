# flow agent api

Flow Agent API 是百炼平台提供的两类核心接口集合：一类用于调用已发布的智能体应用与工作流应用（应用调用接口），另一类用于管理 Prompt 模板、[长期记忆](../concepts/long-term-memory.md)等组件（组件类接口）。两类接口在鉴权方式、Base URL、错误响应格式上均不同，开发者需严格区分使用场景与调用规范。

## 支持的模型/功能

Flow Agent API **不直接暴露大模型选型参数**，其能力由后端智能体或工作流配置决定。当前支持的核心功能包括：

- **应用调用**：通过 DashScope 应用网关调用已发布的智能体应用（Agent App）或工作流应用（Workflow App），适用于终端用户交互场景。
- **[长期记忆](../concepts/long-term-memory.md)（旧）管理**：提供完整的 CRUD 接口（如 `CreateMemory`、`ListMemories`、`CreateMemoryNode` 等），用于构建带状态的智能体对话体验。该能力在 [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md) 文档中集中定义。
- **Prompt 模板管理**：属于百炼 OpenAPI 体系，需通过 `bailian.{regionId}.aliyuncs.com` 调用，具体接口未在本次原始文档中展开，但其存在性已在 [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md) 中明确说明。

> **注意**：文档 5（[长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md)）仅列出接口索引，无功能描述；实际接口细节需查阅其子文档（如文档 4 的 `CreateMemory`）。开发者应以子文档为准，避免仅依赖目录页。

## 关键参数

### 应用调用接口
- `workspaceId`：工作空间 ID，构成 Base URL（`https://{workspaceId}.cn-beijing.maas.aliyuncs.com`）。
- `app_id` 或 `workflow_id`：路径或请求体中指定，标识目标应用。
- `memoryId`（可选）：若启用[长期记忆](../concepts/long-term-memory.md)，需传入由 `CreateMemory` 创建的有效 ID，使智能体在会话中引用对应记忆体。

### 组件类接口（长期记忆等）
- `workspaceId`：必填，位于所有请求路径中（如 `/{{workspaceId}}/memories`）。
- `memoryId`：多数接口（如 `GetMemory`, `CreateMemoryNode`）必需，由 `CreateMemory` 返回。
- `memoryNodeId`：操作记忆片段时必需，由 `CreateMemoryNode` 返回。
- 分页参数：`maxResults`（1–50，默认 10）、`nextToken`（用于分页续查），见 [ListMemories](../../raw/_short/api-bailian-2023-12-29-listmemories-ca86cf5601eec468.md) 和 [ListMemoryNodes](../../raw/_short/api-bailian-2023-12-29-listmemorynodes-ec6bee0a62fb4cb8.md)。

## 使用方式

### 鉴权方式（关键区别）
- **应用调用接口**：使用阿里云百炼 API Key，Header 中传 `Authorization: Bearer <your-api-key>`。API Key 在 [控制台](https://bailian.console.aliyun.com/?tab=model#/api-key) 创建。
- **组件类接口（如长期记忆）**：使用阿里云 AccessKey 签名（`ACS3-HMAC-SHA256`），**不支持 `Bearer` [Token](../concepts/token.md)**。强烈推荐使用阿里云官方 SDK 或 [OpenAPI Explorer](https://api.aliyun.com/) 自动签名，避免手动计算。

### 典型流程（长期记忆）
1. 调用 `POST /{workspaceId}/memories` 创建长期记忆体，获取 `memoryId`；
2. （可选）调用 `POST /{workspaceId}/memories/{memoryId}/memoryNodes` 手动注入初始记忆片段；
3. 调用智能体应用时，在请求体中传入 `"memory_id": "<memoryId>"`；
4. 后续可通过 `GetMemory`、`ListMemoryNodes` 等接口运维记忆数据。

所有组件类接口均支持 OpenAPI Explorer 调试，例如 [CreateMemory](https://api.aliyun.com/api/bailian/2023-12-29/CreateMemory)。

## 限制和注意事项

- **限流策略**：长期记忆相关接口（`CreateMemory`、`UpdateMemory`、`GetMemory` 等）要求两次请求间隔 ≥1 秒，否则可能触发限流（HTTP 429）。详见各接口文档的“限流说明”章节。
- **幂等性**：`CreateMemory` **不具备幂等性**；而 `UpdateMemory`、`GetMemory`、`DeleteMemory`、`ListMemories` 等均为幂等操作（[UpdateMemory](../../raw/_short/api-bailian-2023-12-29-updatememory-b92bc2a2bf604c38.md)、[GetMemory](../../raw/_short/api-bailian-2023-12-29-getmemory-93a2074c0e9ce4e8.md)）。
- **长期记忆限制**：当前长期记忆体**不支持存储与管理用户画像**，相关操作需通过百炼控制台完成（见 [CreateMemory](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md) 说明）。
- **错误处理**：应用调用接口返回 `request_id` 便于排查；组件类接口遵循阿里云 OpenAPI 标准，错误时返回 `Code` 和 `Message` 字段。通用 HTTP 状态码含义参见 [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md)。

## 来源文档

- [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md)
- [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md)
- [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md)
- [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md)
- [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md)
- [UpdateMemory - 更新长期记忆体](../../raw/_short/api-bailian-2023-12-29-updatememory-b92bc2a2bf604c38.md)
- [GetMemory - 获取长期记忆体](../../raw/_short/api-bailian-2023-12-29-getmemory-93a2074c0e9ce4e8.md)
- [DeleteMemory - 删除长期记忆体](../../raw/_short/api-bailian-2023-12-29-deletememory-2e39ced8c987fad3.md)
- [ListMemories - 获取长期记忆体列表](../../raw/_short/api-bailian-2023-12-29-listmemories-ca86cf5601eec468.md)
- [CreateMemoryNode - 创建记忆片段](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md)
- [GetMemoryNode - 获取记忆片段](../../raw/_short/api-bailian-2023-12-29-getmemorynode-c43110862c1879b6.md)
- [UpdateMemoryNode - 更新记忆片段](../../raw/_short/api-bailian-2023-12-29-updatememorynode-c71c6bef92b1ecc3.md)
- [DeleteMemoryNode - 删除记忆片段](../../raw/_short/api-bailian-2023-12-29-deletememorynode-21f72ddcbaecd822.md)
- [ListMemoryNodes - 获取记忆片段列表](../../raw/_short/api-bailian-2023-12-29-listmemorynodes-ec6bee0a62fb4cb8.md)


