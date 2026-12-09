# flow agent api

Flow Agent API 是百炼平台面向智能体应用与工作流应用的调用接口集合，同时包含 Prompt 模板、长期记忆等组件类管理接口。两类接口分属不同网关（DashScope 应用网关与阿里云 OpenAPI），鉴权方式和错误响应结构均不相同，接入前需先区分调用目标。本页汇总接口分类、认证方式、长期记忆接口的参数与限制，供开发者快速集成参考。

## 接口分类与 Base URL

根据 [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md)，Flow Agent API 分为两类：

| 类别 | 覆盖能力 | Base URL |
| --- | --- | --- |
| 应用调用 | 调用已发布的智能体应用、工作流应用 | `https://{workspaceId}.cn-beijing.maas.aliyuncs.com` |
| 组件类接口 | Prompt 模板、长期记忆（旧）、其他组件 | `bailian.{regionId}.aliyuncs.com`，按工作空间路径调用 |

完整目录见 [Flow Agent API](../../raw/application-api-reference/flow-agent-api.md)。

## 认证

两类接口鉴权方式不同，详见 [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md)：

- **应用调用接口**：使用阿里云百炼 API Key（在控制台创建），请求头携带：

  ```text
  Authorization: Bearer <your-api-key>
  ```

- **组件类接口**：属于阿里云 OpenAPI，采用 AccessKey 签名（`ACS3-HMAC-SHA256`），**不支持** `Authorization: Bearer` 方式。推荐使用阿里云 SDK 或 OpenAPI Explorer 发起调用，免去自行计算签名。

组件类接口还支持 RAM 授权，各操作对应权限点形如 `sfm:CreateMemory`、`sfm:ListMemoryNodes`，资源类型均为「全部资源」，无条件关键字与关联操作。

## 长期记忆（旧）接口

> **注意**：该组接口在官方目录中标注为「长期记忆（旧）」，且长期记忆体尚不支持通过 API 存储与管理用户画像（需在控制台操作）。新项目请确认是否有替代方案后再依赖此组接口。

长期记忆用于将对话中的特定信息持久化，供智能体应用在后续对话中引用。典型流程（见 [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md)）：

1. 调用 `CreateMemory` 创建长期记忆体，获取 `memoryId`；
2. 通过 API 调用智能体应用时传入该 `memoryId`，系统会根据对话记录自动创建记忆片段（MemoryNode）；也可调用 `CreateMemoryNode` 手动写入；
3. 引用是**非自动**的——不传 `memoryId` 则不会生效。

### 接口一览

所有接口均以 `/{workspaceId}` 为路径前缀（`workspaceId` 为业务空间 ID，形如 `llm-xxxxxxxxxxxx`）：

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

完整列表见 [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md)。

### 关键参数

- **`description`**（CreateMemory / UpdateMemory 请求体，可选）：记忆体描述，1~50 个字符，支持 Unicode letter 分类字符（含中英文、数字），可包含半角冒号、下划线、句号、短划线。超限返回 `Memory.DescriptionInvalid`。
- **`content`**（[CreateMemoryNode - 创建记忆片段](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md) 请求体，必填）：记忆片段内容，1~200 个字符，支持中文、英文、数字及 `_` `-` `.` `:`。
- **分页参数**（ListMemories / ListMemoryNodes 查询参数）：
  - `maxResults`：每页条数。ListMemories 取值范围 1~50，默认 10；
  - `nextToken`：取上一次响应的 `nextToken`；为空表示结果已全部返回。
- **响应标识**：`memoryId`、`memoryNodeId` 需妥善保管，后续所有相关操作均依赖这两个 ID；每次响应均含 `requestId` 便于排查。

> **注意**：`workspaceId` 在多数接口中标为必填，但 CreateMemoryNode 文档将其标为「可选」，与其他接口不一致。建议始终显式传入，避免歧义。

### 使用示例

创建记忆体并写入片段的响应示例：

```json
// POST /{workspaceId}/memories
{ "memoryId": "6bff4f317a14442fbc9f73d29dbxxxx", "requestId": "17204B98-..." }

// POST /{workspaceId}/memories/{memoryId}/memoryNodes
// body: { "content": "用户喜欢吃西红柿炒鸡蛋" }
{ "memoryNodeId": "68de06c95368463a8be4a84efcxxxxxx", "requestId": "8C56C7AF-..." }
```

可在 OpenAPI Explorer 中直接调试各接口并自动生成 SDK 代码示例。

## 错误处理

据 [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md)，两类接口错误结构不同：

- **应用调用接口**：响应含错误码、错误信息与 `request_id`，以各接口页面为准；
- **组件类接口**：遵循阿里云 OpenAPI 统一结构，错误信息在 `Code` 与 `Message` 字段返回。

常见 HTTP 状态码：400（参数错误）、401（凭证/签名无效）、403（无权限）、404（资源不存在）、429（限流）、500（内部异常）。

长期记忆接口常见业务错误码：

| 错误码 | HTTP | 含义 |
| --- | --- | --- |
| `Memory.DescriptionInvalid` | 400 | 描述信息无效 |
| `Memory.MemoryNodeContentInvalid` | 400 | 记忆片段内容无效 |
| `Memory.MaxResultsInvalid` / `Memory.NextTokenInvalid` | 400 | 分页参数无效 |
| `Memory.MemoryIdNotFound` | 404 | memoryId 不存在或未授权 |
| `Memory.MemoryNodeNotFound` | 404 | 记忆片段不存在 |
| `Memory.InternalError` | 500 | 服务内部异常 |

## 限制与注意事项

- **限流**：长期记忆各接口要求两次请求间隔至少 1 秒，否则可能触发限流（HTTP 429），遇限流请稍后重试。
- **删除不可逆**：DeleteMemory 会永久删除记忆体及其全部记忆片段，无法恢复，删除后 GetMemory 不再返回信息，请谨慎操作。
- **CreateMemory 非幂等**：重复调用会创建多个记忆体，客户端需自行去重。
- **鉴权不可混用**：组件类接口不接受 Bearer API Key，应用调用接口不使用 AccessKey 签名，接入时勿混淆两套凭证。

## 来源文档

- [Flow Agent API](../../raw/application-api-reference/flow-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api)
- [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-overview)
- [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-authentication)
- [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-long-term-memory)
- [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememory)
- [GetMemory - 获取长期记忆体](../../raw/_short/api-bailian-2023-12-29-getmemory-93a2074c0e9ce4e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemory)
- [UpdateMemory - 更新长期记忆体](../../raw/_short/api-bailian-2023-12-29-updatememory-b92bc2a2bf604c38.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememory)
- [DeleteMemory - 删除长期记忆体](../../raw/_short/api-bailian-2023-12-29-deletememory-2e39ced8c987fad3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememory)
- [CreateMemoryNode - 创建记忆片段](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememorynode)
- [ListMemories - 获取长期记忆体列表](../../raw/_short/api-bailian-2023-12-29-listmemories-ca86cf5601eec468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemories)
- [GetMemoryNode - 获取记忆片段](../../raw/_short/api-bailian-2023-12-29-getmemorynode-c43110862c1879b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemorynode)
- [UpdateMemoryNode - 更新记忆片段](../../raw/_short/api-bailian-2023-12-29-updatememorynode-c71c6bef92b1ecc3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememorynode)
- [DeleteMemoryNode - 删除记忆片段](../../raw/_short/api-bailian-2023-12-29-deletememorynode-21f72ddcbaecd822.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememorynode)
- [ListMemoryNodes - 获取记忆片段列表](../../raw/_short/api-bailian-2023-12-29-listmemorynodes-ec6bee0a62fb4cb8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemorynodes)
- [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-errors)


