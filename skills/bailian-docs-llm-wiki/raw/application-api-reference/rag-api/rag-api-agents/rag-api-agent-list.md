---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-agent-list
---

# 查询 Agent 列表

分页查询当前租户下的 Agent 列表。

找到目标服务后，先[核对配置和版本](rag-api-agent-get.md)，再用对应的 ID 调用 [Search](../knowledge/knowledgesearch.md) 或 [Chat](../knowledge/knowledgechat.md)。

<a id="请求"></a>

<a id="h-ragapi-list-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/app/list`

<a id="h-ragapi-list-prereq"></a>

已获取阿里云百炼 API Key 与业务空间 ID，鉴权方式见[API 认证](../rag-api-authentication.md)。本接口为读操作，仅需 API Key。

支持按状态、名称、Agent ID、关联知识库 Pipeline ID 等条件过滤。

[请求体](#h-ragapi-list-req) · [请求示例](#h-ragapi-list-eg) · [返回字段](#h-ragapi-list-dto) · [响应示例](#h-ragapi-list-resp) · [错误码](#h-ragapi-list-err)

<a id="请求体"></a>

<a id="h-ragapi-list-req"></a>

### 请求体

按字段组查找

-   [`data.rows[]`](#kb-out-data--rows)
-   [`data`](#kb-out-data)
-   [`data.rows[].pipeline_list[]`](#kb-out-data--rows-array--pipeline_list)

点按完整路径选中后即可复制。

> **说明**
>
> 知识库开启 Wiki 后，系统会自动创建对应的 **Wiki 检索** 服务。用 `agent_scene=search` + `search_type=wiki`（可加 `pipeline_id`）即可筛出 Wiki 检索服务并取其 `agent_id`，供[知识检索](../knowledge/knowledgesearch.md)的 Wiki 检索使用。关闭 Wiki 不会删除已创建的 Wiki 检索服务，重新开启后原 `agent_id` 恢复可用。详见[Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

<a id="kb-in-agent_scene"></a>

`agent_scene`string必填

示例值 `chat`

Agent 场景取值：  
1\. `chat`（知识问答）  
2\. `search`（知识检索）。

<a id="kb-in-agent_status"></a>

`agent_status`string可选

按状态过滤：`draft` / `deployed`（含 `edited`）/ `deleted`。

<a id="kb-in-agent_name"></a>

`agent_name`string可选

按名称模糊搜索。

<a id="kb-in-agent_id"></a>

`agent_id`string可选

精确匹配 Agent ID。

<a id="kb-in-pipeline_id"></a>

`pipeline_id`string可选

按关联知识库 Pipeline ID 过滤。

<a id="kb-in-search_type"></a>

`search_type`string可选

示例值 `chunk`

按检索类型过滤，仅在 `agent_scene` 为 `search` 时有意义：`chunk`（向量检索）或 `wiki`（Wiki 检索）；不传即不按类型过滤。

<a id="kb-in-page_number"></a>

`page_number`integer可选

示例值 `1`

页码，默认 1。

<a id="kb-in-page_size"></a>

`page_size`integer可选

示例值 `20`

每页条数，默认 10，上限 100。

<a id="请求示例"></a>

<a id="h-ragapi-list-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_INDEX_ID` 换成已开启 Wiki 的知识库 ID。查询 Wiki 服务后，使用 `data.rows[].agent_id` 发起检索。

<a id="sec-tabs"></a>

<a id="问答"></a>

<a id="问答-h4"></a>

#### 问答

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/app/list" \
    --data '{
      "agent_scene": "chat",
      "page_number": 1,
      "page_size": 20
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "agent_scene": "chat",
  "page_number": 1,
  "page_size": 20
}
```

<a id="向量检索"></a>

<a id="向量检索-h4"></a>

#### 向量检索

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/app/list" \
    --data '{
      "agent_scene": "search",
      "search_type": "chunk",
      "page_number": 1,
      "page_size": 20
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "agent_scene": "search",
  "search_type": "chunk",
  "page_number": 1,
  "page_size": 20
}
```

<a id="wiki-检索"></a>

<a id="wiki-检索-h4"></a>

#### Wiki 检索

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-请求命令-tab"></a>

请求命令

<a id="code-code-group-3-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/app/list" \
    --data '{
      "agent_scene": "search",
      "search_type": "wiki",
      "pipeline_id": "YOUR_INDEX_ID",
      "page_number": 1,
      "page_size": 20
    }'
```

<a id="fig-code-group-3-请求体-tab"></a>

请求体

<a id="code-code-group-3-请求体"></a>

```json
{
  "agent_scene": "search",
  "search_type": "wiki",
  "pipeline_id": "YOUR_INDEX_ID",
  "page_number": 1,
  "page_size": 20
}
```

<a id="返回字段"></a>

<a id="h-ragapi-list-dto"></a>

## 返回字段

<a id="kb-out-request_id"></a>

`request_id`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-status_code"></a>

`status_code`integer

响应体中的状态码。排查失败请求时，同时检查 HTTP 状态码和 `code`。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-message"></a>

`message`string

提示信息。

<a id="kb-out-status"></a>

`status`string

请求状态：`SUCCESS` 或 `FAILED`。

<a id="kb-out-success"></a>

`success`boolean

请求是否成功。

<a id="kb-out-data"></a>

`data`object

本次操作的返回数据。

子字段（4）

<a id="kb-out-data--page_number"></a>

`page_number`integer

data.page\_number

当前页码。

<a id="kb-out-data--page_size"></a>

`page_size`integer

data.page\_size

每页条数。

<a id="kb-out-data--total_count"></a>

`total_count`integer

data.total\_count

总记录数。

<a id="kb-out-data--rows"></a>

`rows`array<object>

data.rows

Agent 列表。

子字段（9）

<a id="kb-out-data--rows-array--agent_id"></a>

`agent_id`string

data.rows\[\].agent\_id

Agent ID。

<a id="kb-out-data--rows-array--search_type"></a>

`search_type`string

data.rows\[\].search\_type

检索类型：`chunk`（向量检索）或 `wiki`（Wiki 检索）。仅 `agent_scene` 为 `search` 时返回。关闭 Wiki 不会删除已创建的 Wiki 检索应用；重新开启后原 `agent_id` 恢复可用，但不表示旧页面或版本恢复。

<a id="kb-out-data--rows-array--agent_name"></a>

`agent_name`string

data.rows\[\].agent\_name

Agent 名称。

<a id="kb-out-data--rows-array--agent_scene"></a>

`agent_scene`string

data.rows\[\].agent\_scene

Agent 场景：`chat` 或 `search`。

<a id="kb-out-data--rows-array--agent_status"></a>

`agent_status`string

data.rows\[\].agent\_status

Agent 状态：`draft`、`deployed`、`edited`、`deleted`。

<a id="kb-out-data--rows-array--agent_version"></a>

`agent_version`string

data.rows\[\].agent\_version

Agent 当前版本号。

<a id="kb-out-data--rows-array--create_time"></a>

`create_time`string

data.rows\[\].create\_time

创建时间（ISO 8601 格式）。

<a id="kb-out-data--rows-array--modify_time"></a>

`modify_time`string

data.rows\[\].modify\_time

修改时间（ISO 8601 格式）。

<a id="kb-out-data--rows-array--pipeline_list"></a>

`pipeline_list`array<object>

data.rows\[\].pipeline\_list

关联的知识库列表。

子字段（2）

<a id="kb-out-data--rows-array--pipeline_list-array--pipeline_id"></a>

`pipeline_id`string

data.rows\[\].pipeline\_list\[\].pipeline\_id

知识库 Pipeline ID。

<a id="kb-out-data--rows-array--pipeline_list-array--pipeline_name"></a>

`pipeline_name`string

data.rows\[\].pipeline\_list\[\].pipeline\_name

响应中可能省略此字段。

知识库名称。

<a id="响应示例"></a>

<a id="h-ragapi-list-resp"></a>

### 响应示例

操作成功返回 200。

<a id="code-block"></a>

```json
{
  "request_id": "e5f6a7b8-c9d0-1234-efab-345678901234",
  "status_code": 200,
  "code": "Success",
  "message": "",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "page_number": 1,
    "page_size": 20,
    "total_count": 2,
    "rows": [
      {
        "agent_id": "aid-8f3a1b2c4d5e6f70",
        "agent_name": "客服知识问答助手",
        "agent_scene": "chat",
        "agent_status": "deployed",
        "agent_version": "2",
        "create_time": "2026-07-10T14:30:00",
        "modify_time": "2026-07-15T09:15:00",
        "pipeline_list": [
          {
            "pipeline_id": "pipeline-xxxxxx",
            "pipeline_name": "产品文档知识库"
          }
        ]
      },
      {
        "agent_id": "aid-1a2b3c4d5e6f7a8b",
        "agent_name": "技术文档检索助手",
        "agent_scene": "chat",
        "agent_status": "draft",
        "agent_version": "beta",
        "create_time": "2026-07-12T10:00:00",
        "modify_time": "2026-07-12T10:00:00",
        "pipeline_list": [
          {
            "pipeline_id": "pipeline-yyyyyy",
            "pipeline_name": "技术文档知识库"
          },
          {
            "pipeline_id": "pipeline-zzzzzz",
            "pipeline_name": "FAQ 知识库"
          }
        ]
      }
    ]
  }
}
```

<a id="错误码"></a>

<a id="h-ragapi-list-err"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 请求参数不合法，请检查参数是否完整且类型正确。 |
| 400 | `Index.InvalidParameter` | `agent_scene` 缺失或取值非法；`search_type` 取值非法（须为 `chunk` 或 `wiki`）。 |
| 400 或 401 | `InvalidParameter` | 缺少 `agent_scene` 或 `search_type` 取值无效。即使 HTTP 状态码为 401，也请先检查参数。 |
| 401 | `InvalidApiKey` | API Key 缺失或无效。 |

失败响应示例：

<a id="code-block-2"></a>

```json
{
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status_code": 400,
  "code": "Index.InvalidParameter",
  "message": "请求参数不合法，请检查参数是否完整且类型正确。",
  "status": "FAILED",
  "success": false
}
```
