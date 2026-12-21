---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-delete-category
---

# 删除类目

删除指定的类目。删除后该类目下的文件将变为未归类状态。

删除前先[核对类目 ID](rag-api-list-category.md)，再[检查该类目下的文件](rag-api-list-file.md)。

> **警告**
>
> 此操作不可逆。删除类目后，该类目下的文件将变为未归类状态，且无法恢复原有的类目关联关系。请在调用前确认目标类目已无业务依赖。

<a id="请求"></a>

<a id="h-ragapi-delete-category-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/deleteCategory`

<a id="h-ragapi-delete-category-prereq"></a>

在目标业务空间[获取百炼 API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)，按[鉴权说明](../rag-api-authentication.md)配置请求头。数据导入接口使用 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，路径以 `/api/v1/connector/dash/` 开头。

[请求体](#h-ragapi-delete-category-req) · [请求示例](#h-ragapi-delete-category-eg) · [返回字段](#h-ragapi-delete-category-dto) · [响应示例](#h-ragapi-delete-category-resp) · [错误码](#h-ragapi-delete-category-err)

<a id="请求体"></a>

<a id="h-ragapi-delete-category-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-categoryId"></a>

`categoryId`string必填

示例值 `cate_abc123`

要删除的类目 ID，通过 `listCategory` 获取。

<a id="请求示例"></a>

<a id="h-ragapi-delete-category-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。 将 `YOUR_CATEGORY_ID` 换成[类目 ID](rag-api-list-category.md)。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/deleteCategory" \
    --data '{
      "categoryId": "YOUR_CATEGORY_ID"
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "categoryId": "YOUR_CATEGORY_ID"
}
```

<a id="返回字段"></a>

<a id="h-ragapi-delete-category-dto"></a>

## 返回字段

核对返回的 `data.categoryId`，再按名称查询类目列表，确认目标 ID 已移除。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-message"></a>

`message`string

错误或提示信息，成功时为空字符串。

<a id="kb-out-messageUnmodified"></a>

`messageUnmodified`boolean

消息标记。判断请求是否成功请使用 `code`。

<a id="kb-out-requestId"></a>

`requestId`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-data"></a>

`data`object

删除结果。

子字段（1）

<a id="kb-out-data--categoryId"></a>

`categoryId`string

data.categoryId

已删除的类目 ID。

<a id="kb-out-status"></a>

`status`integer

业务状态码。成功时为 `200`，参数错误时可为 `400`。即使 HTTP 状态码为 200，也要检查本字段与 `code`。

<a id="kb-out-status_code"></a>

`status_code`integer

部分响应包含此状态码。请先检查 `code`，如果返回了 `status`，再核对其值。

<a id="响应示例"></a>

<a id="h-ragapi-delete-category-resp"></a>

### 响应示例

请求成功时返回 HTTP 200。

<a id="code-block"></a>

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

<a id="错误码"></a>

<a id="h-ragapi-delete-category-err"></a>

## 错误码

| 状态码 | 错误码 `code` | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数无效。`message` 示例：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失。`message` 示例：`Invalid API-key provided.` |

HTTP 200 也可能表示业务失败。先检查 `code` 是否为 `Success`，再读取 `data`。部分响应只含 `status_code`，不含 `status`。
