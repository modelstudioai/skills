# flow agent api

Flow Agent API 是百炼平台面向应用侧的一组接口，包含两类：**应用调用**（通过 DashScope 应用网关调用已发布的智能体应用、工作流应用）与 **Flow Agent 组件类接口**（Prompt 模板、长期记忆（旧）、其他组件，走阿里云 OpenAPI）。两类接口的域名、鉴权方式和错误响应结构均不相同，接入前需先区分。本页汇总接口入口、鉴权、长期记忆相关接口的参数与限制。

## 接口构成与调用入口

根据 [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md)：

| 类别 | 网关 / Base URL | 说明 |
| --- | --- | --- |
| 应用调用 | `https://{workspaceId}.cn-beijing.maas.aliyuncs.com` | 调用已发布的智能体应用与工作流应用 |
| 组件类接口（Prompt 模板、长期记忆（旧）、其他） | `bailian.{regionId}.aliyuncs.com` | 百炼 OpenAPI（版本 `2023-12-29`），按业务空间路径 `/{workspaceId}/...` 调用 |

完整目录见 [Flow Agent API](../../raw/application-api-reference/flow-agent-api.md)。

## 认证

两类接口鉴权方式不同，详见 [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md)：

- **应用调用接口**：使用百炼 API Key，请求头 `Authorization: Bearer <your-api-key>`。API Key 在百炼控制台创建。
- **组件类接口**：属于阿里云 OpenAPI，使用 AccessKey 签名（`ACS3-HMAC-SHA256`），**不支持** `Authorization: Bearer`。建议直接用阿里云 SDK 或 OpenAPI Explorer 发起调用，避免手工计算签名。

组件类接口还需 RAM 授权，各接口的权限点形如 `sfm:CreateMemory`、`sfm:ListMemoryNodes`，资源类型为「全部资源」（`*`），不支持资源级授权。

> **注意**：各接口文档中「访问级别」的说明文字为写入（Write）/读取（Read）/列出（List），但表格实际取值为 `create`/`get`/`update`/`delete`/`list`；同时权限点前缀为 `sfm:` 而非产品名 `bailian`。配置 RAM 策略时以表格中的实际 `Action` 字符串为准。

## 长期记忆（旧）接口清单

记忆体（Memory）是容器，记忆片段（MemoryNode）是其中的具体信息条目。全部接口位于 `/{workspaceId}` 路径下：

| 接口 | 方法与路径 | 幂等 |
| --- | --- | --- |
| CreateMemory | `POST /{workspaceId}/memories` | 否 |
| GetMemory | `GET /{workspaceId}/memories/{memoryId}` | 是 |
| UpdateMemory | `PUT /{workspaceId}/memories/{memoryId}` | 是 |
| DeleteMemory | `DELETE /{workspaceId}/memories/{memoryId}` | 是 |
| ListMemories | `GET /{workspaceId}/memories` | 是 |
| CreateMemoryNode | `POST /{workspaceId}/memories/{memoryId}/memoryNodes` | — |
| GetMemoryNode | `GET /{workspaceId}/memories/{memoryId}/memoryNodes/{memoryNodeId}` | — |
| UpdateMemoryNode | `PUT /{workspaceId}/memories/{memoryId}/memoryNodes/{memoryNodeId}` | — |
| DeleteMemoryNode | `DELETE /{workspaceId}/memories/{memoryId}/memoryNodes/{memoryNodeId}` | — |
| ListMemoryNodes | `GET /{workspaceId}/memories/{memoryId}/memoryNodes` | — |

目录见 [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md)。

> **注意**：该组接口在文档中已标注为「旧」版长期记忆，新项目应优先评估控制台的新版长期记忆能力；此外 [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md) 明确说明 API 侧**尚不支持存储与管理用户画像**，用户画像需在控制台操作。

## 关键参数

### 路径参数

- `workspaceId`：业务空间 ID，示例 `llm-xxxxxxxxxxxx`。
- `memoryId`：CreateMemory 返回值，示例 `6bff4f317a14442fbc9f73d29dbxxxx`，需自行持久化保管。
- `memoryNodeId`：CreateMemoryNode 返回值。

> **注意**：[CreateMemoryNode - 创建记忆片段](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md) 将 `workspaceId` 标为「可选」，而其余记忆体/记忆片段接口均标为「必填」。由于 `workspaceId` 是 URL 路径组成部分，实际调用中必须提供，应视为必填。

### 请求体

| 接口 | 字段 | 约束 |
| --- | --- | --- |
| CreateMemory / UpdateMemory | `description`（可选） | 1~50 字符；Unicode letter 分类字符（中英文、数字等），可含 `:` `_` `.` `-` |
| CreateMemoryNode / UpdateMemoryNode | `content`（必填） | 1~200 字符；中文、英文、数字、`_` `-` `.` `:` |

> **注意**：`description` 的官方示例值 `我的大模型应用$APP_ID关于A用户的长期记忆体` 含 `$`，与「仅支持 letter 分类及 `: _ . -`」的字符约束不一致；UpdateMemoryNode 的 `content` 也未重申长度约束。建议按文字约束（不含 `$`）实现校验，示例中的 `$APP_ID` 视为占位符。

### 分页参数（ListMemories / ListMemoryNodes）

- `maxResults`：每页条数。ListMemories 明确取值范围 `[1, 50]`，不传时默认 `10`。
- `nextToken`：上一次响应返回的 `nextToken`；为空表示已取完全部结果。
- 响应含 `totalCount`、`maxResults`、`nextToken` 及列表字段（`memories` / `memoryNodes`）。

> **注意**：[ListMemoryNodes - 获取记忆片段列表](../../raw/_short/api-bailian-2023-12-29-listmemorynodes-ec6bee0a62fb4cb8.md) 未给出 `maxResults` 的取值范围与默认值（示例为 `20`），与 [ListMemories - 获取长期记忆体列表](../../raw/_short/api-bailian-2023-12-29-listmemories-ca86cf5601eec468.md) 的 `[1,50]`/默认 `10` 描述不一致。保守做法是统一按 `1~50` 传值并显式指定 `maxResults`。

## 使用方式

典型的长期记忆接入流程：

1. 调用 `CreateMemory` 创建记忆体，保存返回的 `memoryId`（该接口**不幂等**，重复调用会产生多个记忆体）。
2. 通过应用调用接口调用智能体应用时传入该 `memoryId`；系统会依据对话记录在该记忆体下**自动创建** MemoryNode。记忆引用不是自动生效的，必须显式传 `memoryId`。
3. 如需精确控制记忆内容，用 `CreateMemoryNode` 手动写入，用 `UpdateMemoryNode` / `DeleteMemoryNode` 维护，用 `GetMemoryNode` / `ListMemoryNodes` 读取。
4. 用 `ListMemories` 遍历某业务空间下的记忆体（首页只传 `maxResults`，后续页带上 `nextToken`）。

组件类接口调试可直接在 OpenAPI Explorer 运行，例如 `https://api.aliyun.com/api/bailian/2023-12-29/CreateMemory`，运行成功后可自动生成 SDK 示例代码。

响应示例（CreateMemory）：

```json
{
  "memoryId": "6bff4f317a14442fbc9f73d29dbxxxx",
  "requestId": "17204B98-xxxx-4F9A--2446A84821CA"
}
```

> **注意**：多篇文档的 JSON 响应示例中，`requestId`、`workspaceId`、`content` 等字段值末尾带有 `\n`（如 `"llm-xxxxxxxxxxxx\n"`），属文档排版残留，实际返回值不含换行符，解析时不要依赖示例中的转义字符。

## 错误处理

两类接口的错误结构不同，见 [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md)：

- 应用调用接口：返回错误码、错误信息，并携带 `request_id`，以各接口页面说明为准。
- 组件类接口：遵循阿里云 OpenAPI 统一结构，错误信息在 `Code` 与 `Message` 字段。

通用 HTTP 状态码：

| 状态码 | 含义 |
| --- | --- |
| 400 | 参数缺失、格式错误 |
| 401 | 凭证无效或签名错误 |
| 403 | 无操作权限 |
| 404 | 资源不存在 |
| 429 | 请求过于频繁 |
| 500 | 服务内部异常 |

长期记忆常见业务错误码：

| 错误码 | HTTP | 说明 |
| --- | --- | --- |
| `Memory.DescriptionInvalid` | 400 | `description` 不合法 |
| `Memory.MemoryNodeContentInvalid` | 400 | `content` 不合法 |
| `Memory.MaxResultsInvalid` | 400 | `maxResults` 超出范围 |
| `Memory.NextTokenInvalid` | 400 | `nextToken` 无效 |
| `Memory.MemoryIdNotFound` | 404 | `memoryId` 不存在或无权限 |
| `Memory.MemoryNodeNotFound` | 404 | 记忆片段不存在 |
| `Memory.InternalError` | 500 | 长期记忆服务内部异常 |

> **注意**：`GetMemoryNode`、`DeleteMemoryNode`、`ListMemoryNodes` 的错误码表中列出了 `Memory.MemoryNodeContentInvalid`（内容无效），但这些接口不接收 `content` 请求体，该条目应为错误码表复用导致的冗余项，可忽略。

## 限制与注意事项

- **限流**：所有长期记忆体接口（Create/Get/Update/Delete/List Memories）均要求**两次请求间隔至少 1 秒**，否则可能触发限流；命中限流后稍后重试。批量遍历记忆体/片段时需在客户端做节流。
- **幂等性**：`CreateMemory` 不幂等，其余记忆体 CRUD 接口幂等；重试创建逻辑需自行去重，避免产生冗余记忆体。
- **删除不可逆**：`DeleteMemory` 会连带永久删除该记忆体下的所有 MemoryNode，删除后 `GetMemory` 不再返回信息，无法恢复。参见 [DeleteMemory - 删除长期记忆体](../../raw/_short/api-bailian-2023-12-29-deletememory-2e39ced8c987fad3.md)。
- **凭证隔离**：不要把百炼 API Key 用于组件类接口，也不要用 AccessKey 走 `Authorization: Bearer` 调应用网关，两者会返回 401。
- **ID 保管**：`memoryId`、`memoryNodeId` 需业务侧持久化（通常与终端用户 ID 建立映射），平台不提供按业务标签反查的能力。
- **地域**：应用调用 Base URL 固定为 `cn-beijing` 域名形式，组件类接口按 `regionId` 选择 endpoint，跨地域部署时需分别确认。

## 来源文档

- [Flow Agent API](../../raw/application-api-reference/flow-agent-api.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api)
- [概览](../../raw/application-api-reference/flow-agent-api/flow-agent-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-overview)
- [认证](../../raw/application-api-reference/flow-agent-api/flow-agent-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-authentication)
- [Flow Agent API 错误码](../../raw/application-api-reference/flow-agent-api/flow-agent-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-api-errors)
- [长期记忆（旧）](../../raw/application-api-reference/flow-agent-api/api-bailian-2023-12-29-dir-long-term-memory.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-long-term-memory)
- [CreateMemory - 创建长期记忆体](../../raw/_short/api-bailian-2023-12-29-creatememory-71d9eb60188e5ed4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememory)
- [GetMemory - 获取长期记忆体](../../raw/_short/api-bailian-2023-12-29-getmemory-93a2074c0e9ce4e8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemory)
- [UpdateMemory - 更新长期记忆体](../../raw/_short/api-bailian-2023-12-29-updatememory-b92bc2a2bf604c38.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememory)
- [DeleteMemory - 删除长期记忆体](../../raw/_short/api-bailian-2023-12-29-deletememory-2e39ced8c987fad3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememory)
- [ListMemories - 获取长期记忆体列表](../../raw/_short/api-bailian-2023-12-29-listmemories-ca86cf5601eec468.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemories)
- [CreateMemoryNode - 创建记忆片段](../../raw/_short/api-bailian-2023-12-29-creatememorynode-7e5dec47c8bf17cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-creatememorynode)
- [UpdateMemoryNode - 更新记忆片段](../../raw/_short/api-bailian-2023-12-29-updatememorynode-c71c6bef92b1ecc3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatememorynode)
- [DeleteMemoryNode - 删除记忆片段](../../raw/_short/api-bailian-2023-12-29-deletememorynode-21f72ddcbaecd822.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletememorynode)
- [GetMemoryNode - 获取记忆片段](../../raw/_short/api-bailian-2023-12-29-getmemorynode-c43110862c1879b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getmemorynode)
- [ListMemoryNodes - 获取记忆片段列表](../../raw/_short/api-bailian-2023-12-29-listmemorynodes-ec6bee0a62fb4cb8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listmemorynodes)


