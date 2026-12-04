# flow agent api

Flow Agent API 是百炼平台面向智能体应用与工作流应用的接口集合，覆盖两类能力：通过 DashScope 应用网关调用已发布的应用，以及通过阿里云 OpenAPI 管理 Prompt 模板、长期记忆等组件。两类接口的 Base URL、鉴权方式和错误响应结构均不同，接入前需先区分清楚。本文汇总接口分类、认证方式、长期记忆（旧）系列接口的参数与限制。

## 接口分类与 Base URL

根据 [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md)，Flow Agent API 分为两类：

| 类别 | 用途 | Base URL |
| --- | --- | --- |
| 应用调用 | 调用已发布的智能体应用、工作流应用 | `https://{workspaceId}.cn-beijing.maas.aliyuncs.com` |
| 组件类接口 | Prompt 模板、长期记忆（旧）、其他组件 | `bailian.{regionId}.aliyuncs.com`，按工作空间路径调用 |

完整目录见 [Flow Agent API](../../raw/application-api-reference/flow-agent-api.md)，包含概览、认证、错误码、应用调用、Prompt 模板、长期记忆（旧）与其他组件。

## 认证

两类接口鉴权方式不同，详见 [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md)：

- **应用调用接口**：使用阿里云百炼 API Key（在控制台创建），请求头为：

  ```text
  Authorization: Bearer <your-api-key>
  ```

- **组件类接口**：属于阿里云 OpenAPI，采用 AccessKey 签名（`ACS3-HMAC-SHA256`），**不支持** `Authorization: Bearer` 方式。推荐使用阿里云 SDK 或 OpenAPI Explorer 发起调用，免去自行计算签名。

> **注意**：不要将百炼 API Key 用于组件类接口（如长期记忆），也不要对应用调用接口使用 AccessKey 签名，两者不可混用。

## 长期记忆（旧）接口

[长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md) 提供长期记忆体（Memory）与记忆片段（MemoryNode）的 CRUD 接口，均为组件类接口（OpenAPI，版本 `2023-12-29`）。

### 典型使用流程

1. 调用 [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md) 获取 `memoryId`，并妥善保管——后续所有相关操作都依赖该值。
2. 通过 API 调用智能体应用时传入该 `memoryId`，系统会根据对话记录在该记忆体下自动创建记忆片段；也可调用 CreateMemoryNode 手动创建。
3. 使用 Get/List/Update/Delete 系列接口管理记忆体与片段。

> **注意**：长期记忆体尚不支持通过 API 存储与管理用户画像，需在控制台操作。此外该系列接口标注为"旧"，新项目请留意官方是否有替代方案。

### 接口一览

| 接口 | 方法与路径 | 幂等性 |
| --- | --- | --- |
| CreateMemory | `POST /{workspaceId}/memories` | 否 |
| GetMemory | `GET /{workspaceId}/memories/{memoryId}` | 是 |
| UpdateMemory | `PUT /{workspaceId}/memories/{memoryId}` | 是 |
| DeleteMemory | `DELETE /{workspaceId}/memories/{memoryId}` | 是 |
| ListMemories | `GET /{workspaceId}/memories` | 是 |
| CreateMemoryNode | `POST /{workspaceId}/memories/{memoryId}/memoryNodes` | — |
| GetMemoryNode | `GET .../memoryNodes/{memoryNodeId}` | — |
| UpdateMemoryNode | `PUT .../memoryNodes/{memoryNodeId}` | — |
| DeleteMemoryNode | `DELETE .../memoryNodes/{memoryNodeId}` | — |
| ListMemoryNodes | `GET .../memoryNodes` | — |

### 关键参数

- `workspaceId`（路径，必填）：业务空间 ID，形如 `llm-xxxxxxxxxxxx`。
- `memoryId`（路径）：CreateMemory 返回值。
- `description`（CreateMemory/UpdateMemory 请求体，可选）：1~50 个字符，支持 Unicode letter 分类字符（含中英文、数字），可包含 `:` `_` `.` `-`。
- `content`（CreateMemoryNode/UpdateMemoryNode 请求体，必填）：记忆片段内容，1~200 个字符，支持中文、英文、数字及 `_` `-` `.` `:`。参见 [CreateMemoryNode - 创建记忆片段](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md)。
- 分页参数（ListMemories/ListMemoryNodes）：`maxResults` + `nextToken`。首次查询仅设置 `maxResults`；后续页将上次返回的 `nextToken` 回传，`nextToken` 为空表示结果已全部返回。ListMemories 的 `maxResults` 取值范围 1~50，默认 10。

> **注意**：[CreateMemoryNode](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md) 文档中 `workspaceId` 标注为"可选"，与其他接口的"必填"不一致；由于它是路径参数，实际调用时应始终传入。另外 ListMemoryNodes 未明确给出 `maxResults` 的取值范围与默认值，建议参照 ListMemories 的 1~50 约束并做好参数校验。

### RAM 授权

各接口对应 RAM Action 为 `sfm:<接口名>`（如 `sfm:GetMemory`、`sfm:CreateMemoryNode`），资源类型均为"全部资源"（不支持资源级授权），无条件关键字与关联操作。

## 错误处理

根据 [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md)：

- **应用调用接口**：响应包含错误码、错误信息与 `request_id`，以各接口页面为准。
- **组件类接口**：遵循阿里云 OpenAPI 统一结构，错误信息在 `Code` 与 `Message` 字段返回。

常见 HTTP 状态码：400（参数缺失/格式错误）、401（凭证无效或签名错误）、403（无权限）、404（资源不存在）、429（请求过频）、500（服务内部异常）。

长期记忆系列常见业务错误码：

| 错误码 | HTTP | 含义 |
| --- | --- | --- |
| `Memory.DescriptionInvalid` | 400 | 描述信息无效 |
| `Memory.MemoryNodeContentInvalid` | 400 | 记忆片段内容无效 |
| `Memory.MaxResultsInvalid` / `Memory.NextTokenInvalid` | 400 | 分页参数无效 |
| `Memory.MemoryIdNotFound` | 404 | memoryId 不存在或未授权 |
| `Memory.MemoryNodeNotFound` | 404 | 记忆片段不存在 |
| `Memory.InternalError` | 500 | 长期记忆服务内部异常 |

## 限制与注意事项

- **限流**：长期记忆系列接口要求两次请求间隔至少 1 秒，否则可能触发限流；遇限流请稍后重试。批量操作时需自行控制调用节奏。
- **删除不可逆**：DeleteMemory 会永久删除记忆体及其全部记忆片段，无法恢复，删除后 GetMemory 也无法再获取信息，请谨慎操作。
- **幂等性**：CreateMemory 不具备幂等性，重试可能产生重复记忆体；Get/Update/Delete/List 类接口具备幂等性。
- **调试工具**：组件类接口可在 OpenAPI Explorer（`api.aliyun.com/api/bailian/2023-12-29/<接口名>`）直接运行并自动生成 SDK 示例代码。

## 来源文档

- [Flow Agent API](../../raw/application-api-reference/flow-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api)
- [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-overview)
- [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-authentication)
- [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-errors)
- [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-long-term-memory)
- [GetMemory - 获取长期记忆体](../../raw/_short/api-bailian-2023-12-29-getmemory-93a2074c0e9ce4e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemory)
- [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememory)
- [UpdateMemory - 更新长期记忆体](../../raw/_short/api-bailian-2023-12-29-updatememory-b92bc2a2bf604c38.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememory)
- [ListMemories - 获取长期记忆体列表](../../raw/_short/api-bailian-2023-12-29-listmemories-ca86cf5601eec468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemories)
- [DeleteMemory - 删除长期记忆体](../../raw/_short/api-bailian-2023-12-29-deletememory-2e39ced8c987fad3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememory)
- [GetMemoryNode - 获取记忆片段](../../raw/_short/api-bailian-2023-12-29-getmemorynode-c43110862c1879b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemorynode)
- [CreateMemoryNode - 创建记忆片段](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememorynode)
- [DeleteMemoryNode - 删除记忆片段](../../raw/_short/api-bailian-2023-12-29-deletememorynode-21f72ddcbaecd822.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememorynode)
- [ListMemoryNodes - 获取记忆片段列表](../../raw/_short/api-bailian-2023-12-29-listmemorynodes-ec6bee0a62fb4cb8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemorynodes)
- [UpdateMemoryNode - 更新记忆片段](../../raw/_short/api-bailian-2023-12-29-updatememorynode-c71c6bef92b1ecc3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememorynode)


