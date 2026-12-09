# flow agent api

Flow Agent API 是百炼平台面向已发布应用与 Flow Agent 组件的接口集合，分为**应用调用**和**组件类接口**两大类。前者通过 DashScope 应用网关调用智能体应用与工作流应用，后者属于阿里云 OpenAPI（`bailian/2023-12-29`），提供 Prompt 模板、长期记忆等能力。两类接口的 Base URL、鉴权方式和错误响应结构均不同，接入前需先区分清楚。

## 接口分类与端点

根据 [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md)，两类接口的划分如下：

| 类别 | 用途 | Base URL / 端点 |
| --- | --- | --- |
| 应用调用 | 调用已发布的智能体应用、工作流应用 | `https://{workspaceId}.cn-beijing.maas.aliyuncs.com` |
| 组件类接口 | Prompt 模板、长期记忆（旧）、其他组件 | `bailian.{regionId}.aliyuncs.com`，按工作空间路径调用 |

完整的接口目录见 [Flow Agent API](../../raw/application-api-reference/flow-agent-api.md)。

> **注意**：应用调用的 Base URL 在文档中固定为 `cn-beijing`，而组件类接口使用 `{regionId}` 占位符。跨地域部署时请以控制台实际给出的端点为准，不要直接套用示例域名。

## 认证

两类接口鉴权方式完全不同，详见 [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md)：

- **应用调用接口**：使用百炼 API Key（控制台创建），请求头携带：

  ```text
  Authorization: Bearer <your-api-key>
  ```

- **组件类接口**：属于阿里云 OpenAPI，采用 AccessKey 签名（`ACS3-HMAC-SHA256`），**不支持** `Authorization: Bearer`。推荐使用阿里云 SDK 或 OpenAPI Explorer 发起调用，免去手工计算签名。

组件类接口还支持 RAM 授权，每个操作对应一个权限点（如 `sfm:CreateMemory`、`sfm:ListMemoryNodes`），资源类型均为「全部资源」，即当前不支持资源级授权。给子账号授权时需在 RAM 策略的 `Action` 中显式列出所需操作。

## 长期记忆（旧）接口

长期记忆用于把对话中的特定信息持久化，供智能体在后续对话中引用。数据模型为两层：**长期记忆体（Memory）** → **记忆片段（MemoryNode）**。完整接口清单见 [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md)。

### 记忆体（Memory）

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| CreateMemory | `POST /{workspaceId}/memories` | 创建记忆体，返回 `memoryId`；**不具备幂等性** |
| GetMemory | `GET /{workspaceId}/memories/{memoryId}` | 获取描述信息，幂等 |
| UpdateMemory | `PUT /{workspaceId}/memories/{memoryId}` | 更新描述，幂等 |
| DeleteMemory | `DELETE /{workspaceId}/memories/{memoryId}` | 永久删除，连带删除其下所有记忆片段，不可恢复 |
| ListMemories | `GET /{workspaceId}/memories` | 分页列出记忆体 |

关键参数（参见 [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md)）：

- `workspaceId`（路径，必填）：业务空间 ID，形如 `llm-xxxxxxxxxxxx`。
- `description`（请求体，可选）：1~50 个字符，支持 Unicode letter 分类字符（中英文、数字），可包含 `:` `_` `.` `-`。
- 响应返回 `memoryId` 与 `requestId`，`memoryId` 需自行妥善保存，后续所有相关操作都依赖它。

### 记忆片段（MemoryNode）

| 操作 | 方法与路径 |
| --- | --- |
| CreateMemoryNode | `POST /{workspaceId}/memories/{memoryId}/memoryNodes` |
| GetMemoryNode | `GET /{workspaceId}/memories/{memoryId}/memoryNodes/{memoryNodeId}` |
| UpdateMemoryNode | `PUT /{workspaceId}/memories/{memoryId}/memoryNodes/{memoryNodeId}` |
| DeleteMemoryNode | `DELETE /{workspaceId}/memories/{memoryId}/memoryNodes/{memoryNodeId}` |
| ListMemoryNodes | `GET /{workspaceId}/memories/{memoryId}/memoryNodes` |

`content` 为记忆片段正文，必填，长度 1~200 个字符，支持中文、英文、数字及 `_` `-` `.` `:`。示例：`用户喜欢吃西红柿炒鸡蛋`。

> **注意**：[CreateMemoryNode - 创建记忆片段](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md) 将路径参数 `workspaceId` 标注为「可选」，而同目录下 Get/Update/Delete/List 各接口均标注为「必填」。由于 `workspaceId` 是 URL 路径的组成部分，实际调用时必须提供，建议按必填处理。

### 分页约定

ListMemories 与 ListMemoryNodes 采用 Token 分页：

- 首次请求只设置 `maxResults`；ListMemories 取值范围 `[1, 50]`，不传时默认 `10`。
- 响应中的 `nextToken` 作为下一页凭证回传；`nextToken` 为空表示已取完全部结果。
- 响应同时返回 `totalCount` 表示总条数。

> **注意**：ListMemoryNodes 文档未给出 `maxResults` 的取值范围与默认值（示例值为 `20`），与 ListMemories 的 `[1, 50]`、默认 `10` 不一致。建议统一按不超过 50 传参，并以实际返回的 `maxResults` 为准。

## 典型使用流程

1. 调用 CreateMemory 创建记忆体，保存返回的 `memoryId`。
2. 填充记忆内容，二选一：
   - 手动：调用 CreateMemoryNode 写入指定 `content`；
   - 自动：调用智能体应用时传入 `memoryId`，系统会依据对话记录在该记忆体下自动生成 MemoryNode。
3. 通过应用调用接口发起对话，请求中带上 `memoryId`，智能体即可引用历史记忆。
4. 需要维护时用 Update/Delete 系列接口修正或清理；DeleteMemory 会级联删除全部片段。

> **注意**：长期记忆体尚不支持通过 API 存储与管理**用户画像**，该部分只能在控制台操作。另外此套接口在文档中标记为「长期记忆（旧）」，新项目应确认是否有替代版本再决定接入。

## 错误处理

两类接口的错误结构不同，见 [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md)：

- 应用调用接口：返回错误码、错误信息与 `request_id`。
- 组件类接口：遵循阿里云 OpenAPI 统一结构，错误信息位于 `Code` 与 `Message` 字段。

通用 HTTP 状态码：

| 状态码 | 含义 |
| --- | --- |
| 400 | 参数缺失或格式错误 |
| 401 | 凭证无效或签名错误 |
| 403 | 无操作权限 |
| 404 | 资源不存在 |
| 429 | 请求过于频繁 |
| 500 | 服务内部异常 |

长期记忆常见业务错误码：

| 错误码 | HTTP | 触发场景 |
| --- | --- | --- |
| `Memory.DescriptionInvalid` | 400 | 记忆体描述不符合长度/字符规则 |
| `Memory.MemoryNodeContentInvalid` | 400 | 记忆片段内容非法 |
| `Memory.MaxResultsInvalid` / `Memory.NextTokenInvalid` | 400 | 分页参数非法 |
| `Memory.MemoryIdNotFound` | 404 | memoryId 不存在或无权限 |
| `Memory.MemoryNodeNotFound` | 404 | 记忆片段不存在 |
| `Memory.InternalError` | 500 | 服务内部异常 |

## 限制与注意事项

- **限流**：长期记忆各接口要求两次请求间隔至少 1 秒，否则可能触发限流；命中后稍后重试。批量写入记忆片段时需自行做节流。
- **幂等性**：CreateMemory 明确不具备幂等性，重试可能产生重复记忆体；Get/Update/Delete/List 系列具备幂等性。
- **删除不可逆**：DeleteMemory 会连同其下所有 MemoryNode 一并永久删除，删除后 GetMemory 不再返回任何信息。
- **字符约束**：`description` ≤ 50 字符，`content` ≤ 200 字符，超出会返回 400。
- **调试建议**：组件类接口优先用 OpenAPI Explorer 或官方 SDK 调试，可自动生成签名与示例代码；应用调用接口直接用 API Key 走 HTTP 即可。

## 来源文档

- [Flow Agent API](../../raw/application-api-reference/flow-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api)
- [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-authentication)
- [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-overview)
- [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-errors)
- [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememory)
- [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-long-term-memory)
- [GetMemory - 获取长期记忆体](../../raw/_short/api-bailian-2023-12-29-getmemory-93a2074c0e9ce4e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemory)
- [DeleteMemory - 删除长期记忆体](../../raw/_short/api-bailian-2023-12-29-deletememory-2e39ced8c987fad3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememory)
- [UpdateMemory - 更新长期记忆体](../../raw/_short/api-bailian-2023-12-29-updatememory-b92bc2a2bf604c38.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememory)
- [ListMemories - 获取长期记忆体列表](../../raw/_short/api-bailian-2023-12-29-listmemories-ca86cf5601eec468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemories)
- [GetMemoryNode - 获取记忆片段](../../raw/_short/api-bailian-2023-12-29-getmemorynode-c43110862c1879b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemorynode)
- [CreateMemoryNode - 创建记忆片段](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememorynode)
- [UpdateMemoryNode - 更新记忆片段](../../raw/_short/api-bailian-2023-12-29-updatememorynode-c71c6bef92b1ecc3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememorynode)
- [DeleteMemoryNode - 删除记忆片段](../../raw/_short/api-bailian-2023-12-29-deletememorynode-21f72ddcbaecd822.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememorynode)
- [ListMemoryNodes - 获取记忆片段列表](../../raw/_short/api-bailian-2023-12-29-listmemorynodes-ec6bee0a62fb4cb8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemorynodes)


