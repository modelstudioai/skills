---
source_url: https://help.aliyun.com/zh/model-studio/knowledgesearch
---

# 知识检索

跨多个知识库执行联合语义检索，返回按相关性排序的切片。

<a id="请求语法"></a>

<a id="section-request-syntax-title"></a>

## 请求语法

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search`

请使用[已发布检索服务](../../../application-user-guide/agent-context/knowledge-base/service/rag-knowledge-retrieval.md)的 ID，可从[服务列表](../rag-api-agents/rag-api-agent-list.md)查找。只有知识库 ID 时用[单库检索（Retrieve）](rag-api-retrieve.md)，需要生成回答时用[问答服务（Chat）](knowledgechat.md)。

将 `{workspaceId}` 替换为[业务空间 ID](../rag-api-authentication.md)，使用该空间的 API Key。

HTTP 请求头

<a id="code-block"></a>

```text
POST /api/v1/indices/knowledge/search HTTP/1.1
Host: {workspaceId}.cn-beijing.maas.aliyuncs.com
Authorization: Bearer <API-Key>
Content-Type: application/json
```

[请求参数](#section-request-parameters-title) · [示例](#section-examples-title) · [响应参数](#section-response-parameters-title) · [文档权限](#h-ragapi-knowledge-search-acl) · [错误码](#section-error-codes-title) · [调用限制](#section-interface-description-title)

<a id="请求参数"></a>

<a id="section-request-parameters-title"></a>

### 请求参数

按参数组查找

选择参数组，展开子字段。点按字段下方的完整路径可选中路径，再使用复制命令。

**请求体**

-   [`query_history`](#kb-in-query_history)
-   [`hybrid_rerank`](#kb-in-hybrid_rerank)
-   [`kb_search_configs`](#kb-in-kb_search_configs)
-   [`kb_search_configs[].search_filters`](#kb-in-kb_search_configs-array--search_filters)
-   [`kb_search_configs[].rerank`](#kb-in-kb_search_configs-array--rerank)

**响应**

-   [`data`](#kb-out-data)
-   [`data.nodes`](#kb-out-data--nodes)
-   [`data.nodes[].metadata`](#kb-out-data--nodes-array--metadata)

<a id="kb-in-agent_id"></a>

`agent_id`string必填

知识检索服务 ID，不是知识库 ID，可通过[查询 Agent 列表](../rag-api-agents/rag-api-agent-list.md)获取。  
使用该服务的检索策略；  
检索类型在创建时确定，调用时不可切换。  
Wiki 服务须用 `agent_scene=search` + `search_type=wiki` 查询，不能使用普通 `chunk` 检索服务 ID 代替。

示例：`aid-xxxxxxxxxxxxxxxx`

<a id="kb-in-query"></a>

`query`string条件必填

用于检索的文本。长度不超过 4500 UTF-8 字节。默认 `""`。Wiki 检索时，`query` 必填且不能为空。向量检索时，`query` 和 `images` 至少提供一个。

示例：`推荐一件适合秋冬的运动夹克`

<a id="kb-in-query_history"></a>

`query_history`array<object>可选

多轮对话历史，用于辅助多轮 Query 改写；在知识库开启 **Query 改写**（`enable_rewrite: true`）时生效。默认最多 60 条消息（30 轮对话）。

示例：`[{"role":"user","content":"推荐运动夹克"}]`

子字段（2）

<a id="kb-in-query_history-array--role"></a>

`role`string必填

query\_history\[\].role

消息角色，仅允许 `user` 或 `assistant`。

示例：`user`

<a id="kb-in-query_history-array--content"></a>

`content`string必填

query\_history\[\].content

消息文本内容。元素仅允许包含 `role` 和 `content` 两个字段，传入其他字段返回 `InvalidParameter`。

示例：`推荐一件运动夹克`

<a id="kb-in-images"></a>

`images`array<string>条件必填

图片 URL 数组，图片须可通过公网访问。最多 10 项，检索时使用第一张图片。默认 `[]`。Wiki 检索不支持图片查询。向量检索时，`query` 和 `images` 至少提供一个。

示例：`[]`

<a id="kb-in-agent_version"></a>

`agent_version`string可选

知识检索服务的版本。与 `agent_id` 配合使用；不传时使用当前已发布版本。

<a id="kb-in-enable_kb_router"></a>

`enable_kb_router`boolean可选

是否开启**知识库路由**（对应控制台全局检索配置「知识库路由」）。未传或传 `null` 时沿用服务配置。

示例：`true`

<a id="kb-in-kb_router_model"></a>

`kb_router_model`string可选

知识库路由模型名称。须为非空字符串且属于平台支持的路由模型，否则返回 `InvalidParameter`。

示例：`qwen3.7-plus`

<a id="kb-in-intent_prompt"></a>

`intent_prompt`string可选

自定义知识库路由意图识别提示词。未传或传 `null` 时沿用服务配置。

<a id="kb-in-hybrid_rerank"></a>

`hybrid_rerank`object可选

全局**混排模型**配置（对应控制台全局检索配置「混排模型」与「混排模型模式」）。`model_name` 非空时覆盖各单库排序模型（`rerank`）。

示例：`{"model_name":"qwen3.7-text-rerank","rerank_mode":"qa"}`

子字段（3）

<a id="kb-in-hybrid_rerank--model_name"></a>

`model_name`string可选

hybrid\_rerank.model\_name

**混排模型**名称（如 `qwen3.7-text-rerank`、`qwen3-rerank`、`qwen3-rerank-hybrid`、`qwen3-vl-rerank`）。传入非空值时覆盖各知识库的单库 `rerank` 配置；传空串表示关闭全局混排，改由各单库独立排序。

示例：`qwen3.7-text-rerank`

<a id="kb-in-hybrid_rerank--rerank_mode"></a>

`rerank_mode`string可选

hybrid\_rerank.rerank\_mode

**混排模型模式**取值：  
1\. `qa`（问答模式）  
2\. `similar`（相似模式）  
3\. `custom`（自定义高级模式）

示例：`qa`

<a id="kb-in-hybrid_rerank--rerank_instruct"></a>

`rerank_instruct`string可选

hybrid\_rerank.rerank\_instruct

自定义混排指令，仅在 `rerank_mode` 为 `custom`（自定义高级模式）时生效，最长 500 字符。

<a id="kb-in-rerank_top_n"></a>

`rerank_top_n`integer可选

全局**最大召回数量**（混排后最多返回的切片总数量）。取值范围为 `[1, 200]`。全局 `hybrid_rerank` 生效时，各单库 `rerank_top_n` 同步受此上限约束。

示例：`10`

<a id="kb-in-kb_search_configs"></a>

`kb_search_configs`array<object>可选

知识库独立配置（单库级过滤条件与检索调优配置）。每个元素对应一个已绑定知识库。同一知识库的 `dense_similarity_top_k` 与 `sparse_similarity_top_k` 之和必须不小于该知识库的 `rerank_top_n`，且最多为 400。

示例：`[{"id":"kb_product_001","rerank_top_n":5}]`

子字段（10）

<a id="kb-in-kb_search_configs-array--id"></a>

`id`string必填

kb\_search\_configs\[\].id

知识库 ID，必填且非空，须属于该服务绑定的知识库。同一请求的 `kb_search_configs` 中不可重复。

示例：`kb_product_001`

<a id="kb-in-kb_search_configs-array--search_filters"></a>

`search_filters`array<object>可选

kb\_search\_configs\[\].search\_filters

按自定义元数据过滤时，直接使用已写入索引的字段名。例如，按字符串字段 `department` 过滤可传 `[{"department":"support"}]`。不要在外层添加 `meta`。

过滤条件数组（对应控制台「标签过滤」并支持 `doc_id`、自定义元数据及 Wiki 过滤）。每个元素是一个 JSON 条件对象，各元素按 AND 组合，并追加到服务预设条件之后共同生效（只能收窄范围，传 `[]` 或 `null` 不清空服务预设条件）。  
每个知识库合并后的数组序列化长度不超过 80000 UTF-8 字节。  

示例：`[{"tags":["秋冬","运动"]}]`

子字段（7）

<a id="kb-in-kb_search_configs-array--search_filters-array--tags"></a>

`tags`array<string>可选

kb\_search\_configs\[\].search\_filters\[\].tags

按文档标签过滤。用字符串数组传入标签，同一数组内命中任一标签即可。

<a id="kb-in-kb_search_configs-array--search_filters-array--doc_id"></a>

`doc_id`string | array<string>可选

kb\_search\_configs\[\].search\_filters\[\].doc\_id

按文档 ID 限定检索范围。传入单个 ID 或一组 ID。

<a id="kb-in-kb_search_configs-array--search_filters-array--page_type"></a>

`page_type`string | array<string>可选

kb\_search\_configs\[\].search\_filters\[\].page\_type

仅用于 Wiki 检索。传入一个或多个页面类型，详见 [Wiki 检索](#section-wiki-retrieval)。

<a id="kb-in-kb_search_configs-array--search_filters-array--folder_id"></a>

`folder_id`string可选

kb\_search\_configs\[\].search\_filters\[\].folder\_id

仅用于 Wiki 检索。指定目录 ID，空字符串表示根目录。

<a id="kb-in-kb_search_configs-array--search_filters-array--category_path"></a>

`category_path`array<string>可选

kb\_search\_configs\[\].search\_filters\[\].category\_path

仅用于 Wiki 检索。从根目录到目标目录的名称路径。

<a id="kb-in-kb_search_configs-array--search_filters-array--_operator"></a>

`_operator`string可选

kb\_search\_configs\[\].search\_filters\[\].\_operator

指定组内的逻辑关系。`AND` 要求同时满足，`OR` 要求至少满足一个条件。不同分组之间仍按 `AND` 组合。

<a id="kb-in-kb_search_configs-array--search_filters-array--_conditions"></a>

`_conditions`array<object>可选

kb\_search\_configs\[\].search\_filters\[\].\_conditions

组内的条件列表。要为同一个字段设置多个备选值，可将条件写在不同对象中，并在同组设置 `_operator` 为 `OR`。

<a id="kb-in-kb_search_configs-array--enable_rewrite"></a>

`enable_rewrite`boolean可选

kb\_search\_configs\[\].enable\_rewrite

是否开启该知识库的 **Query 改写**，常与 `query_history` 配合使用。

示例：`true`

<a id="kb-in-kb_search_configs-array--dense_similarity_top_k"></a>

`dense_similarity_top_k`integer可选

kb\_search\_configs\[\].dense\_similarity\_top\_k

**初步向量检索 TopK**，取值范围为 `[0, 200]`。

示例：`50`

<a id="kb-in-kb_search_configs-array--sparse_similarity_top_k"></a>

`sparse_similarity_top_k`integer可选

kb\_search\_configs\[\].sparse\_similarity\_top\_k

**初步关键词检索 TopK**，取值范围为 `[0, 200]`。

示例：`50`

<a id="kb-in-kb_search_configs-array--rerank"></a>

`rerank`object可选

kb\_search\_configs\[\].rerank

单库**排序模型**配置（对应控制台单库「排序模型」与「排序模型模式」）。当全局 `hybrid_rerank` 生效（`model_name` 非空）时该字段被忽略。

示例：`{"model_name":"qwen3.7-text-rerank","rerank_mode":"qa"}`

子字段（3）

<a id="kb-in-kb_search_configs-array--rerank--model_name"></a>

`model_name`string可选

kb\_search\_configs\[\].rerank.model\_name

**排序模型**名称（如 `qwen3.7-text-rerank`、`qwen3-rerank`、`qwen3-vl-rerank` 等）。

示例：`qwen3.7-text-rerank`

<a id="kb-in-kb_search_configs-array--rerank--rerank_mode"></a>

`rerank_mode`string可选

kb\_search\_configs\[\].rerank.rerank\_mode

**排序模型模式**取值：  
1\. `qa`（问答模式）  
2\. `similar`（相似模式）  
3\. `custom`（自定义高级模式）

示例：`qa`

<a id="kb-in-kb_search_configs-array--rerank--rerank_instruct"></a>

`rerank_instruct`string可选

kb\_search\_configs\[\].rerank.rerank\_instruct

自定义排序指令，仅在 `rerank_mode` 为 `custom`（自定义高级模式）时生效，最长 500 字符。

<a id="kb-in-kb_search_configs-array--rerank_min_score"></a>

`rerank_min_score`number可选

kb\_search\_configs\[\].rerank\_min\_score

**相似度阈值**，范围 `[0, 1]`，低于该阈值的切片将被过滤。

示例：`0.3`

<a id="kb-in-kb_search_configs-array--rerank_top_n"></a>

`rerank_top_n`integer可选

kb\_search\_configs\[\].rerank\_top\_n

单库**最大召回数量**（该知识库排序后最多保留的切片数量），取值范围为 `[1, 200]`；全局 `hybrid_rerank` 生效时不超过顶层 `rerank_top_n`。

示例：`5`

<a id="kb-in-kb_search_configs-array--weight"></a>

`weight`number可选

kb\_search\_configs\[\].weight

多库融合时该知识库的**权重**，须大于 `0`（控制台通常配置 `0.5`～`2`，默认 `1`）。

示例：`1.5`

<a id="kb-in-kb_search_configs-array--credibility_level"></a>

`credibility_level`string可选

kb\_search\_configs\[\].credibility\_level

知识库**优先级**（可信度等级），取值 `high`（高）/ `medium`（中）/ `low`（低）。

示例：`high`

<a id="示例"></a>

<a id="section-examples-title"></a>

### 示例

运行 cURL 命令前，设置环境变量 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `agent_id` 换成已发布的检索服务 ID。

<a id="sec-tabs"></a>

<a id="向量检索"></a>

<a id="向量检索-h4"></a>

#### 向量检索

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS -H @- \
    -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search" \
    --data '{
  "agent_id": "aid-xxxxxxxxxxxxxxxx",
  "query": "推荐一件适合秋冬的运动夹克"
}'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "agent_id": "aid-xxxxxxxxxxxxxxxx",
  "query": "推荐一件适合秋冬的运动夹克"
}
```

<a id="fig-code-group-响应节选-tab"></a>

响应节选

<a id="code-code-group-响应节选"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "success": true,
  "status": "SUCCESS",
  "data": {
    "total": 1,
    "nodes": [
      {
        "score": 0.86,
        "text": "防风保暖系列软壳运动夹克",
        "metadata": {
          "doc_id": "YOUR_DOC_ID"
        }
      }
    ]
  }
}
```

使用服务发布时的检索配置。

[服务 ID](#kb-in-agent_id) · [核对响应字段](#section-response-parameters-title)

<a id="按标签过滤"></a>

<a id="按标签过滤-h4"></a>

#### 按标签过滤

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS -H @- \
    -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search" \
    --data '{
  "agent_id": "aid-xxxxxxxxxxxxxxxx",
  "query": "推荐一件适合秋冬的运动夹克",
  "kb_search_configs": [
    {
      "id": "kb_product_001",
      "search_filters": [
        {
          "tags": [
            "秋冬",
            "运动"
          ]
        }
      ]
    }
  ]
}'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "agent_id": "aid-xxxxxxxxxxxxxxxx",
  "query": "推荐一件适合秋冬的运动夹克",
  "kb_search_configs": [
    {
      "id": "kb_product_001",
      "search_filters": [
        {
          "tags": [
            "秋冬",
            "运动"
          ]
        }
      ]
    }
  ]
}
```

<a id="fig-code-group-2-响应节选-tab"></a>

响应节选

<a id="code-code-group-2-响应节选"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "success": true,
  "status": "SUCCESS",
  "data": {
    "total": 1,
    "nodes": [
      {
        "score": 0.86,
        "text": "防风保暖系列软壳运动夹克",
        "metadata": {
          "doc_id": "YOUR_DOC_ID"
        }
      }
    ]
  }
}
```

将 `kb_product_001` 换成服务绑定的知识库 ID，使用库中已有的 [`tags`](#kb-in-kb_search_configs-array--search_filters-array--tags)。

[向量检索 Python 示例](#section-examples-vector)

<a id="wiki-检索"></a>

<a id="wiki-检索-h4"></a>

#### Wiki 检索

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-请求命令-tab"></a>

请求命令

<a id="code-code-group-3-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS -H @- \
    -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search" \
    --data '{
  "agent_id": "aid-wiki-xxxxxxxxxxxx",
  "query": "什么是混合检索",
  "kb_search_configs": [
    {
      "id": "kb_tech_001",
      "search_filters": [
        {
          "page_type": [
            "concept",
            "entity"
          ]
        },
        {
          "category_path": [
            "技术",
            "检索"
          ]
        }
      ]
    }
  ]
}'
```

<a id="fig-code-group-3-请求体-tab"></a>

请求体

<a id="code-code-group-3-请求体"></a>

```json
{
  "agent_id": "aid-wiki-xxxxxxxxxxxx",
  "query": "什么是混合检索",
  "kb_search_configs": [
    {
      "id": "kb_tech_001",
      "search_filters": [
        {
          "page_type": [
            "concept",
            "entity"
          ]
        },
        {
          "category_path": [
            "技术",
            "检索"
          ]
        }
      ]
    }
  ]
}
```

<a id="fig-code-group-3-响应示例-tab"></a>

响应示例

<a id="code-code-group-3-响应示例"></a>

```json
{
  "success": true,
  "status": "SUCCESS",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "data": {
    "total": 1,
    "nodes": [
      {
        "score": 0.87,
        "text": "混合检索\n结合向量召回与关键词召回，通过重排合并相关结果。",
        "metadata": {
          "pipeline_id": "kb_tech_001",
          "wiki_page_id": "wp_xxxxxxxxxxxx",
          "title": "混合检索",
          "summary": "结合向量召回与关键词召回，通过重排合并相关结果。",
          "page_type": "CONCEPT",
          "category_path": [
            "技术",
            "检索"
          ],
          "source_doc_ids": [
            "file_abc_123"
          ],
          "source_type": "WIKI_PAGE"
        }
      }
    ],
    "cost_time": 1840
  },
  "status_code": 200,
  "code": "Success",
  "message": "success"
}
```

使用 Wiki 检索服务 ID。将 `kb_tech_001` 换成绑定的知识库 ID，按实际页面设置 [`page_type`](#kb-in-kb_search_configs-array--search_filters-array--page_type) 和 [`category_path`](#kb-in-kb_search_configs-array--search_filters-array--category_path)。

[Wiki 检索 Python 示例](#section-examples-wiki)

向量检索和 Wiki 检索使用同一接口。服务类型由 `agent_id` 决定，可用的 `search_filters` 字段随类型变化。

[向量检索 Python 示例](#section-examples-vector) · [Wiki 检索 Python 示例](#section-examples-wiki)

<a id="向量检索示例-python-按标签过滤"></a>

<a id="section-examples-vector"></a>

## 向量检索示例（Python，按标签过滤）

将 `{workspaceId}` 替换为业务空间 ID，使用相同空间的 API Key。将 `agent_id` 和 `kb_product_001` 分别替换为向量检索服务 ID 和已绑定的知识库 ID。将 `tags` 中的值替换为文档已有的标签。

<a id="code-block-2"></a>

```python
import os
import requests
resp = requests.post(
    "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search",
    headers={
        "Authorization": f"Bearer {os.getenv('DASHSCOPE_API_KEY')}",
        "Content-Type": "application/json",
    },
    json={
        "agent_id": "aid-xxxxxxxxxxxxxxxx",
        "query": "推荐一件适合秋冬的运动夹克",
        "kb_search_configs": [
            {
                "id": "kb_product_001",
                "search_filters": [
                    {"tags": ["秋冬", "运动"]}
                ],
            }
        ],
    },
)
print(resp.json())
```

<a id="接口说明"></a>

<a id="section-interface-description-title"></a>

## 接口说明

-   **权限要求**：调用本接口需提供阿里云百炼 API Key 及业务空间。在控制台 [API Key 页面](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)及[业务空间管理](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)获取。
-   **调用方式**：HTTP REST，`POST` + `application/json`。Base URL 为 `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，其中 `{workspaceId}` 为业务空间 ID。
-   **前置条件**：调用前须在百炼控制台[知识检索服务页面](https://bailian.console.aliyun.com/cn-beijing/rag/retrieval/list)创建并发布[知识检索](../../../application-user-guide/agent-context/knowledge-base/service/rag-knowledge-retrieval.md)服务，获取 `agent_id`。调用默认沿用已发布服务配置；如需按请求调整，见[在线参数干预](#section-online-param-override)。未发布的服务返回 `RagAgentNotExist`。
-   **限流**：按实例绑定的知识库（pipeline）维度限流；绑定多个知识库时，取其中最低并发能力。标准版固定为 1 QPS（每 10 秒最多 10 次请求）；旗舰版和企业版均可配置 1–200 RCU，1 RCU = 50 QPS。触发限流返回 HTTP 429，错误码 `THROTTLING.pipelineQPSLimit`，请稍后重试。完整规则见[限流](../rag-api-rate-limits.md)。

<a id="在线参数干预"></a>

<a id="section-online-param-override"></a>

## 在线参数干预

调用已发布的知识检索服务（传入 `agent_id`）时，无需重新编辑和发布服务配置，即可在单次请求中动态调整检索、混排与单库排序策略。

-   **服务检索与在线干预**：`agent_id` 必填，默认沿用控制台已发布服务的检索策略；未发布时返回 `RagAgentNotExist`。`agent_version` 不传时使用当前已发布版本。支持在单次请求中动态覆盖知识库路由、混排模型、单库召回与排序等参数，详见[在线参数干预](#section-online-param-override)。
-   **查询意图**：向量检索的 `query` 与 `images` 至少传入一个。`query` 不超过 4500 UTF-8 字节；`images` 最多 10 项，检索时使用第一张图片，纯图片检索仅支持已开启图片抽取的知识库。
-   **多轮对话历史**：支持传入 `query_history` 辅助多轮 Query 改写（默认最多 60 条消息 / 30 轮对话），每项仅允许 `role`（`user` / `assistant`）和 `content` 两个字段；在知识库开启 Query 改写（`enable_rewrite: true`）时生效。

| 参数类型 | 合并规则 | 说明 |
| --- | --- | --- |
| **顶层策略参数**（`enable_kb_router`、`kb_router_model`、`intent_prompt`、`hybrid_rerank`、`rerank_top_n`） | **覆盖（本次请求优先）** | 优先级：**本次请求传入（非 `null`） > 服务已发布配置 > 平台默认值**。未传或传 `null` 时沿用服务配置。 |
| **单库检索调优参数**（`kb_search_configs[]` 内除 `id`、`search_filters` 外的调优字段） | **按字段覆盖** | 按已绑定知识库 `id` 精确匹配后覆盖对应字段；未提及的知识库或未传/传 `null` 的字段自动保留服务配置。 |
| **单库过滤条件**（`kb_search_configs[].search_filters`） | **追加收窄（AND 合并）** | 追加到服务已配置过滤条件末尾共同生效，只能收窄范围；传入 `[]` 或 `null` 不会清空服务预设过滤条件。 |

> **说明**
>
> -   **适用范围**：Wiki 检索以 `search_filters`（`page_type` / `folder_id` / `category_path`）过滤为主，向量切片调优参数不适用于 Wiki 检索。
> -   **安全边界**：`kb_search_configs[].id` 必须属于服务已绑定的知识库，不可在线新增未绑定知识库，且同一请求中不可重复；`name`、`desc` 等元信息字段传入会被忽略。
> -   **全局 `hybrid_rerank` 联动**：当生效的 `hybrid_rerank` 包含非空 `model_name` 时，全局混排模型会统一覆盖各单库的排序模型（`rerank`）配置（单库传入的 `rerank` 不生效），且各知识库的单库最大召回数量（`rerank_top_n`）自动不超过全局最大召回数量（顶层 `rerank_top_n`，取二者较小值）。
> -   **`kb_router_model` 校验**：在线指定 `kb_router_model` 须为非空字符串且属于平台支持的路由模型，否则返回 `InvalidParameter`。
> -   **`null` 值约定**：上述在线覆盖字段显式传 `null` 均视为未传，沿用服务已发布配置，不会清空服务预设配置。

<a id="kb-search-configs"></a>

<a id="section-kb-search-configs"></a>

### kb\_search\_configs

通过 `kb_search_configs` 为每个已绑定的知识库收窄检索范围或调整检索参数。

> **说明**
>
> -   `kb_search_configs[].id` 必须是 agent 离线配置中已绑定的知识库 ID，不能查询未绑定的知识库。
> -   同一请求中 `id` 不能重复。
> -   每个 `kb_search_configs` 元素必须包含 `id` 字段。
> -   `search_filters` 总字节数不超过 80,000 bytes。非结构化知识库支持 `doc_id`、`tags` 及已写入索引的自定义元数据字段（直接以字段名作为条件对象顶层键传入，无需包裹在字面 `meta` 键下）；`tags`、数组型字段值及单层条件数最多 1,000 项。
> -   可过滤字段须为该知识库已写入索引的元数据字段，否则过滤不生效。

<a id="在线参数干预与多轮改写"></a>

### 在线参数干预与多轮改写

<a id="code-block-3"></a>

```bash
curl -X POST "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "aid-xxxxxxxxxxxxxxxx",
    "query": "它支持机洗吗？",
    "query_history": [
      {"role": "user", "content": "推荐一件适合秋冬的运动夹克"},
      {"role": "assistant", "content": "推荐防风保暖系列软壳运动夹克。"}
    ],
    "enable_kb_router": true,
    "kb_router_model": "qwen3.7-plus",
    "rerank_top_n": 5,
    "hybrid_rerank": {
      "model_name": "qwen3.7-text-rerank",
      "rerank_mode": "qa"
    },
    "kb_search_configs": [
      {
        "id": "kb_product_001",
        "enable_rewrite": true,
        "dense_similarity_top_k": 50,
        "sparse_similarity_top_k": 30,
        "rerank_min_score": 0.3,
        "rerank_top_n": 5,
        "weight": 1.2,
        "search_filters": [
          {"tags": ["秋冬", "运动"]}
        ]
      }
    ]
  }'
```

<a id="accordion-search-filters-语法详情"></a>

search\_filters 语法详情

`search_filters` 是一个 JSON 数组，每个元素为一个独立的过滤条件对象。支持的过滤字段如下。

| 字段 | 含义与约束 |
| --- | --- |
| `doc_id` | 仅向量检索支持。文档 ID，字符串或字符串数组（支持多值 IN）。 |
| `tags` | 仅向量检索支持。文档标签，字符串数组；非结构化知识库的顶层数组最多 1000 项。 |
| 自定义元数据字段 | 仅向量检索支持。已写入索引的元数据。直接将字段名作为条件对象顶层键传入（如 `{"department": "采购"}`），字段名与类型由索引确定。 |
| `page_type` | 仅 Wiki 检索支持。页面类型，字符串或字符串数组；支持 SUMMARY / ENTITY / CONCEPT / INDEX / SYNTHESIS / COMPARISON，大小写不敏感。 |
| `folder_id` | 仅 Wiki 检索支持。目录 ID，字符串；空串表示根目录。 |
| `category_path` | 仅 Wiki 检索支持。目录名称路径，字符串数组。 |

Wiki 检索仅支持上述三个过滤字段。使用不支持的字段（如 `tags`）会返回 `InvalidParameter`。如果字段名正确，但 `page_type` 的值拼写错误，接口返回 HTTP 200，结果列表为空。

两种模式均支持以下过滤语法：

-   逻辑分组：`_operator` 指定 AND / OR（大小写不敏感），与 `_conditions` 子条件数组配合使用。
-   字段比较：操作符对象支持 `eq` / `neq` / `like` / `unlike` / `is_null` / `gt` / `gte` / `lt` / `lte`。
-   集合关系：操作符对象支持 `contains` / `ncontains` / `intersect` / `nintersect` / `within` / `nwithin`。

向量检索示例：同时按文档和标签过滤。

<a id="code-block-4"></a>

```json
[
  {
    "doc_id": ["file_abc_123", "file_def_456"]
  },
  {
    "tags": ["合同", "财务"]
  }
]
```

自定义元数据示例：按部门、价格范围和名称过滤，并嵌套 OR 条件组。字段须已写入索引。

<a id="code-block-5"></a>

```json
[
  {
    "department": "采购"
  },
  {
    "price": {"gte": 100, "lte": 500}
  },
  {
    "name": {"like": "张%"}
  },
  {
    "_operator": "OR",
    "_conditions": [
      {"status": "active"},
      {"priority": {"gte": 5}}
    ]
  }
]
```

Wiki 检索示例：检索指定目录路径下的概念页或实体页。

<a id="code-block-6"></a>

```json
[
  {
    "page_type": ["CONCEPT", "ENTITY"]
  },
  {
    "category_path": ["技术", "检索"]
  }
]
```

单个文档 ID 也可传入字符串，例如 `{"doc_id":"file_abc_123"}`；自定义元数据字段例如 `{"custom_field":"value"}`。

**合并规则**：请求中的过滤条件追加到服务预设的 `search_filters` 后，按 AND 关系共同生效。如果只需使用本次请求的过滤条件，请勿在服务配置中设置 `search_filters`。

<a id="响应参数"></a>

<a id="section-response-parameters-title"></a>

## 响应参数

先检查 `success`。检索成功后，从 `data.nodes` 读取结果。`data.total` 是本次返回的结果数，`data.cost_time` 是检索耗时（毫秒）。排查问题时，用 `request_id` 关联日志。

<a id="kb-out-code"></a>

`code`string

业务状态码，`Success` 表示成功；失败时为对应错误码字符串。

<a id="kb-out-status_code"></a>

`status_code`integer

响应体中的业务状态码，成功时为 200。HTTP 状态码请从响应状态行读取。

<a id="kb-out-status"></a>

`status`string

状态枚举，成功 `SUCCESS`，失败 `ERROR`。

<a id="kb-out-success"></a>

`success`boolean

是否成功。**调用方以此字段作为主判定。**

<a id="kb-out-message"></a>

`message`string

状态描述。

<a id="kb-out-request_id"></a>

`request_id`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-data"></a>

`data`object

检索结果、本次返回的结果数和检索耗时。

子字段（3）

<a id="kb-out-data--total"></a>

`total`integer

data.total

本次返回的结果数，即 `nodes` 数组的长度。

<a id="kb-out-data--nodes"></a>

`nodes`array<object>

data.nodes

检索结果节点列表，按相关性排序。结构见下文。

子字段（3）

<a id="kb-out-data--nodes-array--score"></a>

`score`number | null

data.nodes\[\].score

切片与查询的相关性分数。分数越高，相关性越强。取值范围由检索和重排模型决定，不限于 0 到 1。没有分数时可为 `null`。

<a id="kb-out-data--nodes-array--text"></a>

`text`string

data.nodes\[\].text

拼接好的切片文本，按 `字段名: 值` 逐行拼成，默认包含文档名、标题、正文。

<a id="kb-out-data--nodes-array--metadata"></a>

`metadata`object

data.nodes\[\].metadata

文档切片和 Wiki 页返回的字段不同。Wiki 页面请按 `source_type` 判断，并查阅下方的 Wiki 字段。

子字段（35）

<a id="kb-out-data--nodes-array--metadata--doc_id"></a>

`doc_id`string

data.nodes\[\].metadata.doc\_id

文档/数据行 ID。

<a id="kb-out-data--nodes-array--metadata--doc_name"></a>

`doc_name`string

data.nodes\[\].metadata.doc\_name

文档名称。

<a id="kb-out-data--nodes-array--metadata--title"></a>

`title`string

data.nodes\[\].metadata.title

切片标题。

<a id="kb-out-data--nodes-array--metadata--hier_title"></a>

`hier_title`string

data.nodes\[\].metadata.hier\_title

层级标题，按 `>` 分隔。

<a id="kb-out-data--nodes-array--metadata--content"></a>

`content`string

data.nodes\[\].metadata.content

切片正文。

<a id="kb-out-data--nodes-array--metadata--image_url"></a>

`image_url`array<string>

data.nodes\[\].metadata.image\_url

切片包含的图片地址。

<a id="kb-out-data--nodes-array--metadata--audio_url"></a>

`audio_url`array<string>

data.nodes\[\].metadata.audio\_url

切片包含的音频地址。

<a id="kb-out-data--nodes-array--metadata--video_url"></a>

`video_url`array<string>

data.nodes\[\].metadata.video\_url

切片包含的视频地址。

<a id="kb-out-data--nodes-array--metadata--_knowledge_type"></a>

`_knowledge_type`string

data.nodes\[\].metadata.\_knowledge\_type

知识类型，如 `document`、`image`。

<a id="kb-out-data--nodes-array--metadata--_knowledge_scene"></a>

`_knowledge_scene`string

data.nodes\[\].metadata.\_knowledge\_scene

知识场景，如 `basic_document_qa`、`image_qa`。

<a id="kb-out-data--nodes-array--metadata--pipeline_id"></a>

`pipeline_id`string

data.nodes\[\].metadata.pipeline\_id

所属知识库 ID。

<a id="kb-out-data--nodes-array--metadata--workspace_id"></a>

`workspace_id`string

data.nodes\[\].metadata.workspace\_id

所属业务空间 ID。

<a id="kb-out-data--nodes-array--metadata--_id"></a>

`_id`string

data.nodes\[\].metadata.\_id

切片 ID。

<a id="kb-out-data--nodes-array--metadata--nid"></a>

`nid`string

data.nodes\[\].metadata.nid

文档解析 layout ID。

<a id="kb-out-data--nodes-array--metadata--page_number"></a>

`page_number`array<integer>

data.nodes\[\].metadata.page\_number

切片所属页码列表。

<a id="kb-out-data--nodes-array--metadata--doc_url"></a>

`doc_url`string

data.nodes\[\].metadata.doc\_url

原始文档 URL。

<a id="kb-out-data--nodes-array--metadata--_score"></a>

`_score`number

data.nodes\[\].metadata.\_score

相关性分数。

<a id="kb-out-data--nodes-array--metadata--_rc_v_score"></a>

`_rc_v_score`number

data.nodes\[\].metadata.\_rc\_v\_score

向量匹配分数。

<a id="kb-out-data--nodes-array--metadata--_rc_t_score"></a>

`_rc_t_score`number

data.nodes\[\].metadata.\_rc\_t\_score

关键词匹配分数。

<a id="kb-out-data--nodes-array--metadata--_score_with_weight"></a>

`_score_with_weight`number

data.nodes\[\].metadata.\_score\_with\_weight

加权相关性分数。

<a id="kb-out-data--nodes-array--metadata--_rank_weight"></a>

`_rank_weight`number

data.nodes\[\].metadata.\_rank\_weight

排序权重。

<a id="kb-out-data--nodes-array--metadata--is_displayed_chunk_content"></a>

`is_displayed_chunk_content`boolean

data.nodes\[\].metadata.is\_displayed\_chunk\_content

切片的检索标记。在知识库中[更新切片](../rag-api-chunks/rag-api-update-chunk.md#kb-in-isDisplayedChunkContent)后，语义检索会自动排除标记为 `false` 的切片，无需修改检索服务配置。

Wiki 页面字段

<a id="kb-out-data--nodes-array--metadata--wiki_page_id"></a>

`wiki_page_id`string

data.nodes\[\].metadata.wiki\_page\_id

Wiki 页面 ID。

<a id="kb-out-data--nodes-array--metadata--slug"></a>

`slug`string

data.nodes\[\].metadata.slug

库内唯一的页面短链标识，例如 `concept/rag`。

<a id="kb-out-data--nodes-array--metadata--aliases"></a>

`aliases`array<string>

data.nodes\[\].metadata.aliases

页面别名。

<a id="kb-out-data--nodes-array--metadata--summary"></a>

`summary`string

data.nodes\[\].metadata.summary

页面摘要。

<a id="kb-out-data--nodes-array--metadata--page_type"></a>

`page_type`string

data.nodes\[\].metadata.page\_type

页面类型，以大写形式返回。支持的类型见 [Wiki 检索](#section-wiki-retrieval)。

<a id="kb-out-data--nodes-array--metadata--folder_id"></a>

`folder_id`string

data.nodes\[\].metadata.folder\_id

所属目录 ID，空字符串表示根目录。

<a id="kb-out-data--nodes-array--metadata--category_path"></a>

`category_path`array<string>

data.nodes\[\].metadata.category\_path

从根目录到当前目录的名称路径。

<a id="kb-out-data--nodes-array--metadata--wiki_path"></a>

`wiki_path`string

data.nodes\[\].metadata.wiki\_path

页面在知识库中的路径。

<a id="kb-out-data--nodes-array--metadata--depth"></a>

`depth`integer

data.nodes\[\].metadata.depth

页面在目录树中的深度。

<a id="kb-out-data--nodes-array--metadata--sort_order"></a>

`sort_order`integer

data.nodes\[\].metadata.sort\_order

页面在同级目录中的排序序号。

<a id="kb-out-data--nodes-array--metadata--source_doc_ids"></a>

`source_doc_ids`array<string>

data.nodes\[\].metadata.source\_doc\_ids

生成页面时引用的源文档 ID 列表。

<a id="kb-out-data--nodes-array--metadata--version"></a>

`version`integer

data.nodes\[\].metadata.version

页面版本号，从 1 开始。

<a id="kb-out-data--nodes-array--metadata--source_type"></a>

`source_type`string

data.nodes\[\].metadata.source\_type

Wiki 页面命中时为 `WIKI_PAGE`。

<a id="kb-out-data--cost_time"></a>

`cost_time`integer

data.cost\_time

本次检索耗时（毫秒）。

> **说明**
>
> 以 `_` 开头的字段是内部打分用，版本间可能变，不要写进业务逻辑。表格型知识库还会额外返回用户表格里的业务字段（字段名因表结构而异，比如商品库可能返回 `product_id`、`product_name`、`category` 等），这些字段随表结构变化。

响应示例（节选）

<a id="code-block-7"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "success": true,
  "status": "SUCCESS",
  "data": {
    "total": 1,
    "nodes": [
      {
        "score": 0.86,
        "text": "防风保暖系列软壳运动夹克",
        "metadata": {
          "doc_id": "YOUR_DOC_ID"
        }
      }
    ]
  }
}
```

<a id="企业版知识库-acl"></a>

<a id="h-ragapi-knowledge-search-acl"></a>

## 企业版知识库 ACL

企业版知识库（`enterprise-pro`）支持文档级权限过滤。通过请求头 `X-DashScope-Rag-IdentityTags` 传入用户身份标签，值为 JSON 数组字符串，例如 `["u:dtalk:10086","d:dtalk:4521"]`。

-   身份标签必须由业务服务端构造并注入，不能由终端拼接。
-   对企业版知识库，不传身份标签时按公开身份处理，只能命中公开文档。
-   检索服务仅绑定非企业版知识库时，传入身份标签会返回 `AclNotEnabled`。
-   **多规格混绑**：同一检索服务同时绑定企业版与标准版或旗舰版知识库时，系统按知识库规格区分处理。仅企业版知识库执行 ACL 过滤，标准版或旗舰版知识库不执行过滤，其资料仍可能返回。如需全范围严格按身份隔离，请勿混绑非企业版知识库。

设置业务空间 ID（`WORKSPACE_ID`），将 `agent_id` 替换为已发布的检索服务 ID。以下示例模拟钉钉用户 `10086`，该用户属于部门 `4521` 和群组 `cidABC`：

用同一查询分别测试匹配、不匹配和不传身份标签三种情况，按 `metadata.doc_id` [验证权限过滤](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-acl.md#verify-search-acl)。

详见[企业版知识库 ACL](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-acl.md)和[ACL 端到端实践](../../../application-user-guide/agent-context/knowledge-base/best-practices/acl-best-practice.md)。

传入身份标签

<a id="code-block-8"></a>

```bash
curl -X POST "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H 'X-DashScope-Rag-IdentityTags: ["u:dtalk:10086","d:dtalk:4521","g:dtalk:cidABC"]' \
  -d '{
    "agent_id": "aid-xxxxxxxxxxxxxxxx",
    "query": "项目报销由谁审批？"
  }'
```

<a id="wiki-检索-2"></a>

<a id="section-wiki-retrieval"></a>

## Wiki 检索

知识库开启 Wiki 后，系统会自动创建对应的 Wiki 检索服务。用[查询 Agent 列表](../rag-api-agents/rag-api-agent-list.md)（`agent_scene=search` + `search_type=wiki`）取得 Wiki 检索服务的 `agent_id`，传入本接口即可检索 Wiki 页面。检索类型在服务创建时确定，调用时不可切换。功能说明见[Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

> **警告**
>
> `agent_id` 是知识检索服务 ID，**不是**知识库 ID（`pipeline_id`）；误传知识库 ID 会报 `RagAgentGroupNotExist`（`Agent application not found.`）。

首次检索时，先只传 `agent_id` 和非空的 `query`。确认有结果后，再逐项添加过滤条件。

1.  在[Wiki 页面列表](../rag-api-wiki-pages/rag-api-wiki-list-pages.md)中查找与 `data.nodes[].metadata.wiki_page_id` 相同的 `rows[].wiki_page_id`。页面较多时请翻页查找。
2.  检查命中页面的 `metadata.source_doc_ids` 是否包含预期的文件 ID。若来源不符，请核对检索服务绑定的知识库和页面内容。
3.  只查概念页时，将 `kb_search_configs[].id` 设为知识库 ID，在同一对象的 `search_filters` 中传入 `[{"page_type":["concept"]}]`。检查命中页面的 `metadata.page_type` 是否为 `CONCEPT`。

Wiki 检索与向量检索的差异：

-   `query` 必填，缺失或为空串返回 `InvalidParameter`。
-   不支持向量检索的 `doc_id`、`tags` 与自定义元数据过滤；`kb_search_configs[].search_filters` 仅支持 `page_type`、`folder_id`、`category_path`。
-   命中结果 `metadata.source_type` 为 `WIKI_PAGE`，返回 `wiki_page_id`、`title`、`summary`、`page_type`、`slug`、`wiki_path`、`category_path`、`source_doc_ids`、`version` 等页面元数据；`text` 默认由页面标题和摘要组成，不保证是完整正文，关键内容请核对来源文档（`source_doc_ids`）。

Wiki 过滤字段：

| 过滤字段 | 说明 |
| --- | --- |
| `page_type` | 页面类型，字符串或字符串数组，支持 `SUMMARY` / `ENTITY` / `CONCEPT` / `INDEX` / `SYNTHESIS` / `COMPARISON`，大小写不敏感 |
| `folder_id` | 目录 ID，字符串，空串表示根目录 |
| `category_path` | 从根目录到当前目录的名称路径，字符串数组 |

> **说明**
>
> 过滤字段的**值**非法（如 `page_type` 拼写错误）不会报错，而是返回空结果，请以返回的 `page_type` 等枚举值为准。

<a id="wiki-检索-python-示例"></a>

<a id="section-examples-wiki"></a>

### Wiki 检索 Python 示例

将 `{workspaceId}`、`agent_id` 和 `kb_tech_001` 分别替换为业务空间 ID、Wiki 检索服务 ID 和关联的知识库 ID。

<a id="code-block-9"></a>

```python
import os
import requests
# agent_id 换成 Wiki 类型的检索应用，即按 Wiki 页面召回
resp = requests.post(
    "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search",
    headers={
        "Authorization": f"Bearer {os.getenv('DASHSCOPE_API_KEY')}",
        "Content-Type": "application/json",
    },
    json={
        "agent_id": "aid-wiki-xxxxxxxxxxxx",
        "query": "什么是混合检索",
        "kb_search_configs": [
            {
                "id": "kb_tech_001",
                "search_filters": [
                    {"page_type": ["concept", "entity"]},
                    {"category_path": ["技术", "检索"]},
                ],
            }
        ],
    },
)
print(resp.json())
```

<a id="错误码"></a>

<a id="section-error-codes-title"></a>

## 错误码

失败时 `success` 为 `false`、`status` 为 `ERROR`、`status_code` 为业务状态码、`code` 为错误码字符串、`message` 为描述，`request_id` 必返回。**始终校验**`success`**，而非仅依赖 HTTP 状态码**；排查问题提供 `request_id`。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | InvalidParameter | 请求参数无效。多种参数错误都返回此码，仅凭错误码无法精准定位错误原因，请参照 `message` 字段，常见场景见下表。 |
| 401 | InvalidApiKey | 鉴权失败，API Key 无效或缺失。 |

**常见参数错误场景**

| 场景 | 错误码 | 错误信息 |
| --- | --- | --- |
| `agent_id` 缺失 | `InvalidParameter` | `agent_id is required` |
| `query` 缺失 | `InvalidParameter` | `query is required` |
| kb\_id 不属于 agent 绑定的知识库 | `InvalidParameter` | `kb not bound to agent: {id}` |
| kb\_id 重复 | `InvalidParameter` | `duplicate kb id in kb_search_configs: {id}` |
| kb\_id 为空 | `InvalidParameter` | `kb_search_configs[{i}].id is required` |
| search\_filters 总字节数超限 | `InvalidParameter` | `search_filters total bytes must less than 80000` |
| 非结构化 tags/数组字段超限 | `InvalidParameter` | `search_filters[{i}].tags array size must not exceed 1000` |
| Wiki 检索 `query` 缺失或为空串 | `InvalidParameter` | `Required parameter(query) missing or invalid ... Query is required for wiki retrieval.` |
| Wiki 检索使用不支持的过滤字段 | `InvalidParameter` | `... Wiki search_filters contains invalid key 'tags'. Allowed: [page_type, folder_id, category_path].` |
| 绑定的知识库未全部开启 Wiki | `WikiNotEnabled` | `wiki is not enabled, pipeline_id: kb_xxx` |
| `agent_id` 传入知识库 ID 或服务不存在 | `RagAgentGroupNotExist` | `Agent application not found.` |
| `query_history` 非数组或元素结构非法 | `InvalidParameter` | `query_history must be an array` / `... Each element in query_history must be a JSON object.` |
| `query_history` 超条数上限 | `InvalidParameter` | `Parameter(query_history.size) exceeds the limit of (60)` |
| `enable_kb_router` 非布尔值 | `InvalidParameter` | `enable_kb_router must be a boolean` |
| `kb_router_model` 为空或使用了不支持的路由模型 | `InvalidParameter` | `kb_router_model must be a non-blank string` / `kb_router_model is not supported: <model>` |
| `hybrid_rerank` 非 JSON 对象 | `InvalidParameter` | `hybrid_rerank must be an object` |
| 顶层 `rerank_top_n` 非整数或越界 | `InvalidParameter` | `rerank_top_n must be an integer` / `rerank_top_n must in [1, 200]` |
