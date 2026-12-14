---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-delete-category
---

# 删除类目

删除指定的类目。删除后该类目下的文件将变为未归类状态。

<a id="前提"></a>

<a id="h-ragapi-delete-category-prereq"></a>

## 前提

已获取阿里云百炼 API Key（[控制台 API Key 页面](https://bailian.console.aliyun.com/?tab=model#/api-key)）并完成鉴权配置，详见 [Knowledge（原RAG） API 概览](../rag-api-overview.md)与[鉴权](../rag-api-authentication.md)。数据导入接口与其他 Knowledge API（原RAG API） 使用相同的 Base URL 与鉴权方式，路径前缀为 `/api/v1/connector/dash/`。

<a id="接口"></a>

<a id="h-ragapi-delete-category-endpoint"></a>

## 接口

**POST** `/api/v1/connector/dash/deleteCategory`

> **警告**
>
> 此操作不可逆。删除类目后，该类目下的文件将变为未归类状态，且无法恢复原有的类目关联关系。请在调用前确认目标类目已无业务依赖。

<a id="请求体"></a>

<a id="h-ragapi-delete-category-req"></a>

## 请求体

| 字段 | 必填 | 类型 | 说明 | 示例值 |
| --- | --- | --- | --- | --- |
| `categoryId` | 是 | string | 要删除的类目 ID，通过 `listCategory` 获取。 | `cate_abc123` |

<a id="请求示例"></a>

<a id="h-ragapi-delete-category-eg"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "$BASE_URL/api/v1/connector/dash/deleteCategory" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "categoryId": "cate_abc123"
  }'
```

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`{workspace_id}` 为业务空间 ID），`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-ragapi-delete-category-resp"></a>

## 响应示例

成功返回 200。

<a id="code-block-2"></a>

```json
{
  "code": "Success",
  "message": "",
  "messageUnmodified": false,
  "requestId": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
  "data": {
    "categoryId": "cate_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx"
  },
  "status": 200
}
```

<a id="响应字段"></a>

<a id="h-ragapi-delete-category-dto"></a>

### 响应字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `code` | string | 响应码，成功时为 `Success`。 |
| `message` | string | 错误或提示信息，成功时为空字符串。 |
| `requestId` | string | 请求唯一标识，排查问题时请提供此 ID。 |
| `data` | object | 删除结果。 子字段见下表。 |
| `status` | integer | 业务状态码。成功为 `200`，参数错误等失败场景为 `400`。注意失败时 HTTP 状态码仍为 200，需根据本字段与 `code` 判断结果。 |

**`data` 子字段**

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `categoryId` | string | 已删除的类目 ID |

<a id="错误码"></a>

<a id="h-ragapi-delete-category-err"></a>

## 错误码

| HTTP 状态码 | 错误码 `code` | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数无效。`message` 示例：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失。`message` 示例：`Invalid API-key provided.` |

业务失败时 HTTP 状态码仍为 200，需根据响应体中的 `status` 与 `code` 判断结果。
