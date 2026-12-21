---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-add-category
---

# 新增类目

在当前业务空间下创建新的类目，用于组织和管理数据文件。

创建文件类目。要在已有类目下创建子类目，先[查询父类目 ID](rag-api-list-category.md)。

<a id="请求"></a>

<a id="h-ragapi-add-category-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/addCategory`

<a id="h-ragapi-add-category-prereq"></a>

在目标业务空间[获取百炼 API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)，按[鉴权说明](../rag-api-authentication.md)配置请求头。数据导入接口使用 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，路径以 `/api/v1/connector/dash/` 开头。

[请求体](#h-ragapi-add-category-req) · [请求示例](#h-ragapi-add-category-eg) · [返回字段](#h-ragapi-add-category-dto) · [响应示例](#h-ragapi-add-category-resp) · [错误码](#h-ragapi-add-category-err)

<a id="请求体"></a>

<a id="h-ragapi-add-category-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-categoryName"></a>

`categoryName`string必填

示例值 `产品文档`

类目名称，长度 1–20 个字符。

<a id="kb-in-categoryType"></a>

`categoryType`string必填

示例值 `UNSTRUCTURED`

类目类型，仅支持 `UNSTRUCTURED`。

<a id="kb-in-parentCategoryId"></a>

`parentCategoryId`string可选

父类目 ID，创建子类目时传入。

<a id="kb-in-connectorId"></a>

`connectorId`string可选

数据集 ID，将类目关联到指定数据集。要将文件上传到自有 OSS 存储，在顶层类目示例的请求体中加入 `"connectorId": "YOUR_CONNECTOR_ID"`，将占位符替换为[新增数据集](rag-api-add-connector.md)返回的 `data.connectorId`。

<a id="请求示例"></a>

<a id="h-ragapi-add-category-eg"></a>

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
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/addCategory" \
    --data '{
      "categoryName": "产品文档",
      "categoryType": "UNSTRUCTURED"
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "categoryName": "产品文档",
  "categoryType": "UNSTRUCTURED"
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
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/connector/dash/addCategory" \
    --data '{
      "categoryName": "产品文档",
      "categoryType": "UNSTRUCTURED",
      "parentCategoryId": "YOUR_PARENT_ID"
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "categoryName": "产品文档",
  "categoryType": "UNSTRUCTURED",
  "parentCategoryId": "YOUR_PARENT_ID"
}
```

<a id="返回字段"></a>

<a id="h-ragapi-add-category-dto"></a>

## 返回字段

保存 `data.categoryId`。创建子类目时将它填入 `parentCategoryId`，查询子类目时填入 [`parentId`](rag-api-list-category.md#kb-in-parentId)。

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

子字段（2）

<a id="kb-out-data--categoryId"></a>

`categoryId`string

data.categoryId

新创建的类目 ID。

<a id="kb-out-data--categoryName"></a>

`categoryName`string

data.categoryName

类目名称。

<a id="kb-out-status"></a>

`status`integer

业务状态码。成功时为 `200`，参数错误时可为 `400`。即使 HTTP 状态码为 200，也要检查本字段与 `code`。

<a id="响应示例"></a>

<a id="h-ragapi-add-category-resp"></a>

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
    "categoryId": "cate_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx_xxxxxx",
    "categoryName": "_tmp_example"
  },
  "status": 200
}
```

<a id="错误码"></a>

<a id="h-ragapi-add-category-err"></a>

## 错误码

| 状态码 | 错误码 `code` | 说明 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 请求参数无效。`message` 示例：`Required parameter missing or invalid.` |
| 401 | `InvalidApiKey` | 鉴权失败，API Key 无效或缺失。`message` 示例：`Invalid API-key provided.` |

HTTP 200 也可能表示业务失败。先检查 `code` 是否为 `Success`，再读取 `data`。部分响应只含 `status_code`，不含 `status`。
