---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-update-connector
---

# 开启或关闭数据集 ACL

开启或关闭文件数据集的 ACL 权限。关闭成功后清空数据集内文件的当前权限。

启用后按来源检查权限。手动上传或 OSS 文件可[批量设置文件 ACL](rag-api-batch-update-file-acl.md)，钉钉文档按[权限同步步骤](../../../application-user-guide/agent-context/knowledge-base/best-practices/acl-best-practice.md)验证。

<a id="前提"></a>

<a id="h-ragapi-update-connector-prereq"></a>

## 前提

已获取阿里云百炼 API Key（[控制台 API Key 页面](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)）并完成鉴权配置，详见 [Knowledge（原RAG） API 概览](../rag-api-overview.md)与[鉴权](../rag-api-authentication.md)。数据导入接口与其他 Knowledge API（原RAG API） 使用相同的 Base URL 与鉴权方式，路径前缀为 `/api/v1/connector/dash/`。

<a id="接口"></a>

<a id="h-ragapi-update-connector-endpoint"></a>

## 接口

**POST** `/api/v1/connector/dash/updateConnector`

> **说明**
>
> `aclEnabled` 传 `false` 时，服务端会查询知识库引用情况；关闭成功后清空数据集内文件的当前权限。

<a id="请求体"></a>

<a id="h-ragapi-update-connector-req"></a>

## 请求体

| 字段 | 必填 | 类型 | 说明 | 示例值 |
| --- | --- | --- | --- | --- |
| `connectorId` | 是 | string | 当前工作空间内目标 FILE 数据集的 ID。 | `conn_abc123` |
| `aclEnabled` | 是 | boolean | `true` 开启；`false` 关闭，服务端会查询知识库引用情况。关闭成功后清空数据集内文件的当前权限。 | `true` |

<a id="请求示例"></a>

<a id="h-ragapi-update-connector-eg"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "$BASE_URL/api/v1/connector/dash/updateConnector" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "connectorId": "conn_abc123",
    "aclEnabled": true
  }'
```

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`{workspace_id}` 为业务空间 ID），`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-ragapi-update-connector-resp"></a>

## 响应示例

成功返回 200。

<a id="code-block-2"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {
    "connectorId": "conn_abc123"
  },
  "requestId": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

<a id="响应字段"></a>

<a id="h-ragapi-update-connector-dto"></a>

### 响应字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `code` | string | 响应码，成功时为 `Success`。失败时返回业务错误码。 |
| `message` | string | 错误或提示信息，成功时为空字符串。失败时说明原因。 |
| `requestId` | string | 请求唯一标识，排查问题时请提供此 ID。 |
| `data` | object | 更新结果。子字段见下表。 |
| `status` | integer | 业务状态码。成功为 `200`，参数错误等失败场景为 `400`。注意失败时 HTTP 状态码仍为 200，需根据本字段与 `code` 判断结果。 |

**`data` 子字段**

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `connectorId` | string | 成功时返回本次更新的数据集 ID |

<a id="错误码"></a>

<a id="h-ragapi-update-connector-err"></a>

## 错误码

| HTTP 状态码 | 错误码 `code` | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数无效。`message` 示例：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失。`message` 示例：`Invalid API-key provided.` |

业务失败时 HTTP 状态码仍为 200，需根据响应体中的 `status` 与 `code` 判断结果。

开启 ACL 失败时，`message` 可能为 `当前工作空间没有符合条件的企业级知识库，无法开启 ACL` 或 `暂时无法查询开启资格，请稍后重试`。关闭 ACL 失败时，`message` 可能为 `数据集已被知识库引用，无法关闭 ACL` 或 `暂时无法查询知识库引用，请稍后重试`。
