---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-retrieve
---

# 单库检索（Retrieve）

使用知识库 ID 检索单个文档搜索类知识库，返回相关文本切片。可按文档过滤并追溯来源。

<a id="请求"></a>

<a id="request"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve`

无需发布检索服务。在北京地域使用[同一业务空间的 API Key 和空间 ID](../rag-api-authentication.md)。使用 AccessKey 签名的 SDK 请参见 [OpenAPI Retrieve](../../../_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md)。

[请求体](#body) · [请求示例](#examples) · [过滤条件](#filters) · [返回结果](#result) · [文档权限](#h-ragapi-retrieve-acl)

<a id="请求体"></a>

<a id="body"></a>

### 请求体

按参数组查找

选择参数组，展开子字段。点按字段下方的完整路径可选中路径，再使用复制命令。

**请求体**

-   [`search_filters`](#kb-in-search_filters)

**响应**

-   [`data`](#kb-out-data)
-   [`data.nodes`](#kb-out-data--nodes)
-   [`data.nodes[].metadata`](#kb-out-data--nodes-array--metadata)

<a id="kb-in-index_id"></a>

`index_id`string必填

文档搜索类知识库的 ID。

<a id="kb-in-query"></a>

`query`string必填

要检索的问题，至少 1 个字符。

<a id="kb-in-rerank_top_n"></a>

`rerank_top_n`integer可选

取值范围 1–200 · 默认值 5

重排后最多返回的切片数。示例请求 2 条，匹配不足时返回更少。

为什么不能用 `top_k`？

仅传 `top_k` 可能返回 HTTP 200，但不会按该值限制结果。请使用 `rerank_top_n`。

<a id="kb-in-rerank_min_score"></a>

`rerank_min_score`number可选

取值范围 \[0, 1\]

保留重排分数大于或等于该值的切片。省略时沿用建库配置。显式传 `0` 可将本次检索的阈值降至 `0`。

阈值与返回条数

阈值设为 `0.99` 时，即使 `rerank_top_n` 为 `2`，也可能只返回一条结果或没有结果。

<a id="kb-in-dense_similarity_top_k"></a>

`dense_similarity_top_k`integer可选

最小值 0 · 默认上限 100

向量检索的候选切片数。传 `0` 关闭本次向量检索。省略或传 `null` 时沿用建库配置。账号提额后，上限可高于 `100`。参见[候选数上限](#candidate-limits)。只需限制最终返回条数时，设置 [`rerank_top_n`](#kb-in-rerank_top_n) 即可。

<a id="kb-in-sparse_similarity_top_k"></a>

`sparse_similarity_top_k`integer可选

最小值 0 · 默认上限 100

关键词检索的候选切片数。传 `0` 关闭本次关键词检索。省略或传 `null` 时沿用建库配置。

向量检索和关键词检索的候选数不能同时为 `0`。用建库配置补齐未指定的值后，两者之和必须大于或等于 `rerank_top_n`，否则返回 HTTP 400（`Index.InvalidParameter`）。例如，`rerank_top_n` 为 `5` 且关闭向量检索时，请将 `sparse_similarity_top_k` 设为至少 `5`。

<a id="candidate-limits"></a>

**候选数上限**

每路默认最多召回 `100` 个候选切片。账号提额后可使用更高的上限，例如 `200`。目前无法通过控制台或 API 查询上限。如需提额，请提交工单。

单路超限和两路合计不足都会返回 HTTP 400（`Index.InvalidParameter`）。先查看 `message`。单路超限时，消息会列出参数名和当前允许的范围，例如 `dense_similarity_top_k not in [0, 100]`。如果两路都在允许范围内，请检查候选数之和是否小于 `rerank_top_n`。

<a id="kb-in-search_filters"></a>

`search_filters`array<object>可选

每个对象表示一组条件，组与组之间按 AND 组合。自定义元数据直接用已写入索引的字段名作为键。参见[过滤示例](#filters)。

子字段（5）

<a id="kb-in-search_filters-array--tags"></a>

`tags`array<string>可选

search\_filters\[\].tags

按标签检索。多份文档共享同一标签时，都可能命中。使用 AccessKey 的 Python SDK 时，需将标签数组序列化为 JSON 字符串，见 [SDK 过滤示例](../../../_short/sdk-retrieve-07166703b922bb79.md#sdk-filters)。

<a id="kb-in-search_filters-array--doc_id"></a>

`doc_id`string可选

search\_filters\[\].doc\_id

限定为一份文档。通过[查询文档列表](../rag-api-documents/rag-api-list-documents.md)获取文档 ID，再用响应中的 `metadata.doc_id` 核对来源。

<a id="kb-in-search_filters-array--is_displayed_chunk_content"></a>

`is_displayed_chunk_content`string可选

search\_filters\[\].is\_displayed\_chunk\_content

对文档搜索类知识库，传入字符串 `"true"` 只检索标记为参与检索的切片。省略此条件时，标记为 `false` 的切片仍可能命中。请勿用该标记代替[文档权限控制](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-acl.md)。

<a id="kb-in-search_filters-array--_operator"></a>

`_operator`string可选

search\_filters\[\].\_operator

指定组内的逻辑关系。默认值为 `AND`，要求同时满足，`OR` 要求至少满足一个条件。不同分组之间仍按 `AND` 组合。

<a id="kb-in-search_filters-array--_conditions"></a>

`_conditions`array<object>可选

search\_filters\[\].\_conditions

组内的条件列表。要为同一个字段设置多个备选值，可将条件写在不同对象中，并在同组设置 `_operator` 为 `OR`。

<a id="请求示例"></a>

<a id="examples"></a>

### 请求示例

运行 cURL 命令前，设置环境变量 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_INDEX_ID` 换成[知识库 ID](../rag-api-knowledge-base/rag-api-list-indices.md)。

<a id="sec-tabs"></a>

<a id="基础检索"></a>

<a id="基础检索-h4"></a>

#### 基础检索

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- \
    -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve" \
    --data '{
  "index_id": "YOUR_INDEX_ID",
  "query": "星野A17手机的价格是多少？",
  "rerank_top_n": 2
}'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "query": "星野A17手机的价格是多少？",
  "rerank_top_n": 2
}
```

<a id="fig-code-group-响应节选-tab"></a>

响应节选

<a id="code-code-group-响应节选"></a>

```json
{
  "data": {
    "nodes": [
      {
        "text": "星野A17手机售价 2399 元。",
        "score": 0.9985604882240295,
        "metadata": {
          "doc_id": "YOUR_DOC_ID"
        }
      }
    ]
  }
}
```

查看 [`rerank_top_n`](#kb-in-rerank_top_n) · [核对切片来源](#result) · [更多过滤条件](#filters)

<a id="指定文档"></a>

<a id="指定文档-h4"></a>

#### 指定文档

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- \
    -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve" \
    --data '{
  "index_id": "YOUR_INDEX_ID",
  "query": "星野A17手机的价格是多少？",
  "rerank_top_n": 2,
  "search_filters": [
    {
      "doc_id": "YOUR_DOC_ID"
    }
  ]
}'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "query": "星野A17手机的价格是多少？",
  "rerank_top_n": 2,
  "search_filters": [
    {
      "doc_id": "YOUR_DOC_ID"
    }
  ]
}
```

将 `YOUR_DOC_ID` 换成基础检索返回的 `metadata.doc_id`。

查看 [`doc_id`](#kb-in-search_filters-array--doc_id) · [核对切片来源](#result) · [更多过滤条件](#filters)

<a id="分数阈值"></a>

<a id="分数阈值-h4"></a>

#### 分数阈值

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-请求命令-tab"></a>

请求命令

<a id="code-code-group-3-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- \
    -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve" \
    --data '{
  "index_id": "YOUR_INDEX_ID",
  "query": "星野A17手机的价格是多少？",
  "rerank_top_n": 2,
  "rerank_min_score": 0.99
}'
```

<a id="fig-code-group-3-请求体-tab"></a>

请求体

<a id="code-code-group-3-请求体"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "query": "星野A17手机的价格是多少？",
  "rerank_top_n": 2,
  "rerank_min_score": 0.99
}
```

查看 [`rerank_min_score`](#kb-in-rerank_min_score) · [核对切片来源](#result) · [更多过滤条件](#filters)

将示例问题换成资料中能回答的问题。

<a id="验证过滤条件和重排阈值"></a>

<a id="filters"></a>

## 验证过滤条件和重排阈值

先记录不加过滤条件时命中的 `metadata.doc_id`，再使用以下示例中的条件检索。将示例值替换为库内的实际标签或文档 ID，比较两次返回的来源。

单独验证分数阈值时，去掉 `search_filters`。对同一问题，比较设置 [rerank\_min\_score](#kb-in-rerank_min_score) 前后的切片数量和分数。

<a id="sec-tabs-2"></a>

<a id="按标签"></a>

<a id="按标签-h4"></a>

#### 按标签

<a id="code-block"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "query": "星野A17手机的价格是多少？",
  "rerank_top_n": 2,
  "search_filters": [{"tags": ["manual_v2"]}]
}
```

<a id="按文档"></a>

<a id="按文档-h4"></a>

#### 按文档

<a id="code-block-2"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "query": "星野A17手机的价格是多少？",
  "rerank_top_n": 2,
  "search_filters": [{"doc_id": "YOUR_DOC_ID"}]
}
```

<a id="按切片标记"></a>

<a id="按切片标记-h4"></a>

#### 按切片标记

<a id="code-block-3"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "query": "星野A17手机的价格是多少？",
  "rerank_top_n": 2,
  "search_filters": [{"is_displayed_chunk_content": "true"}]
}
```

<a id="满足任一条件"></a>

<a id="满足任一条件-h4"></a>

#### 满足任一条件

<a id="code-block-4"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "query": "星野 A17 手机的价格是多少？",
  "rerank_top_n": 2,
  "search_filters": [
    {
      "_operator": "OR",
      "_conditions": [
        {"doc_id": "FIRST_DOC_ID"},
        {"doc_id": "SECOND_DOC_ID"}
      ]
    }
  ]
}
```

<a id="按重排分数"></a>

<a id="按重排分数-h4"></a>

#### 按重排分数

<a id="code-block-5"></a>

```json
{
  "index_id": "YOUR_INDEX_ID",
  "query": "星野A17手机的价格是多少？",
  "rerank_top_n": 2,
  "rerank_min_score": 0.99
}
```

<a id="检查结果"></a>

<a id="result"></a>

## 检查结果

检查 HTTP 状态和[业务错误](../rag-api-errors.md#parse-error)，再遍历 `data.nodes`。对每条命中结果，读取 `text` 并用 `metadata.doc_id` 核对来源。若结果为空，先去掉过滤条件复测，再检查[文档状态](../../../application-user-guide/agent-context/knowledge-base/data-connection-overview/documents.md)和[切片内容](../rag-api-chunks/rag-api-list-chunks.md)。

<a id="kb-out-code"></a>

`code`string

业务响应码。成功时为 `Success`。

<a id="kb-out-status_code"></a>

`status_code`integer

HTTP 状态码。

<a id="kb-out-request_id"></a>

`request_id`string

请求 ID。排查问题时请保留此值。

<a id="kb-out-data"></a>

`data`object

本次检索的命中结果和统计信息。

子字段（3）

<a id="kb-out-data--nodes"></a>

`nodes`array<object>

data.nodes

每个元素对应一个命中的切片，按相关性分数从高到低排列。

子字段（3）

<a id="kb-out-data--nodes-array--text"></a>

`text`string

data.nodes\[\].text

原文片段。

<a id="kb-out-data--nodes-array--score"></a>

`score`number

data.nodes\[\].score

业务逻辑请使用 `data.nodes[].score` 作为切片的主相关性分数。接口只返回最终结果，无法从该分数还原向量检索、关键词检索和重排各阶段的全部候选。

<a id="kb-out-data--nodes-array--metadata"></a>

`metadata`object

data.nodes\[\].metadata

切片的来源和属性。可用字段因文档类型和解析方式而异。

子字段（18）

<a id="kb-out-data--nodes-array--metadata--doc_id"></a>

`doc_id`string

data.nodes\[\].metadata.doc\_id

源文档 ID。指定文档检索时，用它核对切片来源。

<a id="kb-out-data--nodes-array--metadata--_id"></a>

`_id`string

data.nodes\[\].metadata.\_id

切片 ID。每个命中的切片均返回此字段。

<a id="kb-out-data--nodes-array--metadata--_score"></a>

`_score`number

data.nodes\[\].metadata.\_score

切片的最终相关性分数。每个命中的切片均返回此字段。 单库检索中，当前值与 [`data.nodes[].score`](#kb-out-data--nodes-array--score) 相同，但不保证始终相等。

<a id="kb-out-data--nodes-array--metadata--_rc_v_score"></a>

`_rc_v_score`number

data.nodes\[\].metadata.\_rc\_v\_score

向量召回的匹配分数。仅在启用向量检索且该路命中此切片时返回。关闭该路检索或该路未命中时，响应中省略此字段，不返回 `null`。客户端可按可选的 `number` 解析。

<a id="kb-out-data--nodes-array--metadata--_rc_t_score"></a>

`_rc_t_score`number

data.nodes\[\].metadata.\_rc\_t\_score

关键词召回的匹配分数。仅在启用关键词检索且该路命中此切片时返回。关闭该路检索或该路未命中时，响应中省略此字段，不返回 `null`。客户端可按可选的 `number` 解析。

<a id="kb-out-data--nodes-array--metadata--doc_name"></a>

`doc_name`string

data.nodes\[\].metadata.doc\_name

源文档名称。

<a id="kb-out-data--nodes-array--metadata--pipeline_id"></a>

`pipeline_id`string

data.nodes\[\].metadata.pipeline\_id

切片所属的知识库 ID。

<a id="kb-out-data--nodes-array--metadata--content"></a>

`content`string

data.nodes\[\].metadata.content

文档片段内容。

<a id="kb-out-data--nodes-array--metadata--title"></a>

`title`string

data.nodes\[\].metadata.title

文档标题。

<a id="kb-out-data--nodes-array--metadata--nid"></a>

`nid`string

data.nodes\[\].metadata.nid

切片在知识库中的唯一编号。

<a id="kb-out-data--nodes-array--metadata--doc_url"></a>

`doc_url`string

data.nodes\[\].metadata.doc\_url

源文档的访问地址。

<a id="kb-out-data--nodes-array--metadata--file_path"></a>

`file_path`string

data.nodes\[\].metadata.file\_path

源文档在数据中心的路径。

<a id="kb-out-data--nodes-array--metadata--workspace_id"></a>

`workspace_id`string

data.nodes\[\].metadata.workspace\_id

所属业务空间 ID。

<a id="kb-out-data--nodes-array--metadata--hier_title"></a>

`hier_title`string

data.nodes\[\].metadata.hier\_title

切片所在章节的标题层级。

<a id="kb-out-data--nodes-array--metadata--page_number"></a>

`page_number`array

data.nodes\[\].metadata.page\_number

切片所在页码，适用于 PDF 等分页文档。

<a id="kb-out-data--nodes-array--metadata--image_url"></a>

`image_url`array

data.nodes\[\].metadata.image\_url

切片中包含的图片地址列表。

<a id="kb-out-data--nodes-array--metadata--is_displayed_chunk_content"></a>

`is_displayed_chunk_content`boolean

data.nodes\[\].metadata.is\_displayed\_chunk\_content

切片的参与检索标记。按标记筛选时，在 [过滤条件](#filters) 中传字符串值。

<a id="kb-out-data--nodes-array--metadata--source"></a>

`source`integer

data.nodes\[\].metadata.source

切片的来源类型。

<a id="kb-out-data--total"></a>

`total`integer

data.total

命中的切片总数。

<a id="kb-out-data--isDowngrade"></a>

`isDowngrade`boolean

data.isDowngrade

本次检索是否发生降级。

<a id="kb-out-success"></a>

`success`boolean

请求是否成功。

<a id="kb-out-message"></a>

`message`string

响应说明。失败时结合 `code` 排查。

<a id="kb-out-status"></a>

`status`string

请求状态，取值为 `SUCCESS` 或 `FAILED`。

响应示例（节选）

<a id="code-block-6"></a>

```json
{
  "data": {
    "nodes": [
      {
        "text": "星野A17手机售价 2399 元。",
        "score": 0.9985604882240295,
        "metadata": {
          "doc_id": "YOUR_DOC_ID"
        }
      }
    ]
  }
}
```

<a id="企业版知识库-acl"></a>

<a id="h-ragapi-retrieve-acl"></a>

## 企业版知识库 ACL

单库检索（`POST /api/v1/indices/rag/index/retrieve`）支持对企业版知识库（`enterprise-pro`）执行文档级权限过滤。通过可选请求头 `X-DashScope-Rag-IdentityTags` 传入用户身份标签，值为 JSON 数组字符串，例如 `["u:dtalk:10086","d:dtalk:4521"]`。

-   单次请求最多传入 100 个身份标签，单个标签最长 512 个字符。
-   身份标签必须由业务服务端构造并注入，禁止由终端拼接。
-   省略该请求头时按公开身份处理，只能命中公开文档。
-   对标准版或旗舰版等非企业版知识库传入身份标签会返回 `AclNotEnabled`。

设置 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`，将 `YOUR_INDEX_ID` 换成[企业版知识库 ID](../rag-api-knowledge-base/rag-api-list-indices.md)。

需要按员工身份隔离文档时，可保持请求体不变，分别使用匹配、不匹配的身份标签以及省略请求头进行[权限验证](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-acl.md#verify-search-acl)。详见[企业版知识库 ACL](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-acl.md)和[ACL 端到端实践](../../../application-user-guide/agent-context/knowledge-base/best-practices/acl-best-practice.md)。

传入身份标签

<a id="code-block-7"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- \
    -H "Content-Type: application/json" \
    -H 'X-DashScope-Rag-IdentityTags: ["u:dtalk:10086","d:dtalk:4521"]' \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve" \
    --data '{
  "index_id": "YOUR_INDEX_ID",
  "query": "星野A17手机的价格是多少？",
  "rerank_top_n": 2
}'
```

通过检索服务配置多库路由或重排序时，请[发布检索服务](../../../application-user-guide/agent-context/knowledge-base/service/rag-knowledge-retrieval.md)并调用 [Search](knowledgesearch.md)。已有 AccessKey 签名客户端时，也可以在 [OpenAPI Retrieve](../../../_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md#api-detail-36) 中设置 `EnableReranking` 开启单库重排序（该字段仅适用于 OpenAPI AccessKey 签名接口）。

需要生成回答时使用 [Chat](knowledgechat.md)。完整代码见[Python、cURL 和 Node.js 示例](../../../application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md#fa1aa9ede9zck)。
