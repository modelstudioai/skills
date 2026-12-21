---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-list-category
---

# 查询类目列表

查询当前业务空间下的类目列表，支持按类型、名称、父类目和数据集 ID 过滤。

查询文件类目。在 `data.categoryList` 中找到目标类目，复制 `categoryId` 用于上传或查询文件。

<a id="请求"></a>

<a id="h-ragapi-list-category-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/listCategory`

<a id="h-ragapi-list-category-prereq"></a>

在目标业务空间[获取百炼 API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)，按[鉴权说明](../rag-api-authentication.md)配置请求头。数据导入接口使用 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，路径以 `/api/v1/connector/dash/` 开头。

[请求体](#h-ragapi-list-category-req) · [请求示例](#h-ragapi-list-category-eg) · [返回字段](#h-ragapi-list-category-dto) · [响应示例](#h-ragapi-list-category-resp) · [错误码](#h-ragapi-list-category-err)

<a id="请求体"></a>

<a id="h-ragapi-list-category-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)
-   [`data.categoryList[]`](#kb-out-data--categoryList)

点按完整路径选中后即可复制。

<a id="kb-in-type"></a>

`type`string必填

示例值 `UNSTRUCTURED`

类目类型。当前仅支持 `UNSTRUCTURED`（非结构化数据类目）。

<a id="kb-in-parentId"></a>

`parentId`string可选

父类目 ID，用于查询子类目。

<a id="kb-in-categoryName"></a>

`categoryName`string可选

输入完整类目名，例如 `ProductDocs`。建议保留原名称的大小写。只输入前缀 `Product` 可能查不到该类目。

<a id="kb-in-connectorId"></a>

`connectorId`string可选

数据集 ID，按数据集过滤类目。

<a id="kb-in-nextToken"></a>

`nextToken`string可选

分页游标，首次查询不传；翻页时传入上一页响应返回的 nextToken 值。

<a id="kb-in-maxResult"></a>

`maxResult`integer可选

每页返回的类目数量，默认 20。注意参数名为 maxResult（单数），传入 maxResults（复数）会被静默忽略。

<a id="请求示例"></a>

<a id="h-ragapi-list-category-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。

<a id="sec-tabs"></a>

<a id="顶层类目"></a>

<a id="顶层类目-h4"></a>

#### 顶层类目

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/listCategory" \
    --data '{
      "type": "UNSTRUCTURED"
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "type": "UNSTRUCTURED"
}
```

<a id="子类目"></a>

<a id="子类目-h4"></a>

#### 子类目

把 `YOUR_PARENT_ID` 换成父类目的 `categoryId`。

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/listCategory" \
    --data '{
      "type": "UNSTRUCTURED",
      "parentId": "YOUR_PARENT_ID"
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "type": "UNSTRUCTURED",
  "parentId": "YOUR_PARENT_ID"
}
```

<a id="下一页"></a>

<a id="下一页-h4"></a>

#### 下一页

沿用上一页的筛选条件，并填入返回的 `data.nextToken`。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-请求命令-tab"></a>

请求命令

<a id="code-code-group-3-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/listCategory" \
    --data '{
      "type": "UNSTRUCTURED",
      "nextToken": "YOUR_NEXT_TOKEN"
    }'
```

<a id="fig-code-group-3-请求体-tab"></a>

请求体

<a id="code-code-group-3-请求体"></a>

```json
{
  "type": "UNSTRUCTURED",
  "nextToken": "YOUR_NEXT_TOKEN"
}
```

<a id="返回字段"></a>

<a id="h-ragapi-list-category-dto"></a>

## 返回字段

上传时，把 `data.categoryList[].categoryId` 传给[申请租约](rag-api-upload-lease.md)的 `category`。查询文件时，传给[文件列表](rag-api-list-file.md)的 `categoryId`。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-message"></a>

`message`string

错误或提示信息，成功时为空字符串。

<a id="kb-out-requestId"></a>

`requestId`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-data"></a>

`data`object

本次请求的返回数据。

子字段（5）

<a id="kb-out-data--hasNext"></a>

`hasNext`boolean

data.hasNext

是否还有下一页。

<a id="kb-out-data--maxResult"></a>

`maxResult`integer

data.maxResult

本次请求的每页条数。

<a id="kb-out-data--totalCount"></a>

`totalCount`integer

data.totalCount

符合条件的总条数。

<a id="kb-out-data--categoryList"></a>

`categoryList`array<object>

data.categoryList

类目列表。

子字段（4）

<a id="kb-out-data--categoryList-array--categoryId"></a>

`categoryId`string

data.categoryList\[\].categoryId

类目 ID。

<a id="kb-out-data--categoryList-array--categoryName"></a>

`categoryName`string

data.categoryList\[\].categoryName

类目名称。

<a id="kb-out-data--categoryList-array--type"></a>

`type`string

data.categoryList\[\].type

类目类型，仅 `UNSTRUCTURED`。

<a id="kb-out-data--categoryList-array--isDefault"></a>

`isDefault`boolean

data.categoryList\[\].isDefault

是否为默认类目。

<a id="kb-out-data--nextToken"></a>

`nextToken`string

data.nextToken

下一页的游标。`data.hasNext` 为 `true` 时，保留原筛选条件，将本字段作为下次请求的 `nextToken`。为 `false` 时停止翻页，响应可能省略本字段。

<a id="kb-out-status"></a>

`status`integer

业务状态码。成功时为 `200`，参数错误时可为 `400`。即使 HTTP 状态码为 200，也要检查本字段与 `code`。

<a id="响应示例"></a>

<a id="h-ragapi-list-category-resp"></a>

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
    "hasNext": false,
    "maxResult": 20,
    "totalCount": 2,
    "maxId": 100602,
    "categoryList": [
      {
        "categoryId": "cate_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx",
        "categoryName": "cscd",
        "type": "UNSTRUCTURED",
        "isDefault": false
      }
    ]
  },
  "status": 200
}
```

<a id="错误码"></a>

<a id="h-ragapi-list-category-err"></a>

## 错误码

| 状态码 | 错误码 `code` | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数无效。`message` 示例：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失。`message` 示例：`Invalid API-key provided.` |

HTTP 200 也可能表示业务失败。先检查 `code` 是否为 `Success`，再读取 `data`。部分响应只含 `status_code`，不含 `status`。
