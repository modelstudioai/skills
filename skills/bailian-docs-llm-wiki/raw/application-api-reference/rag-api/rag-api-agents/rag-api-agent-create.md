---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-agent-create
---

# 创建 Agent

创建一个新的 RAG Agent，初始状态为 draft，版本为 beta。

<a id="请求"></a>

<a id="h-ragapi-create-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/app/create`

<a id="h-ragapi-create-prereq"></a>

用同一业务空间的 ID 和百炼 API Key [配置 Knowledge API 鉴权](../rag-api-authentication.md)。创建 Agent 需要知识库-创建权限，由[业务空间成员管理](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)中的角色决定，详见[权限要求](rag-api-agent-overview.md)。

Agent 是知识问答/检索能力的封装实体，包含模型配置、检索策略、安全策略等。创建后 Agent 处于草稿（`draft`）状态，可通过[更新 Agent](rag-api-agent-update.md)接口修改配置，通过[发布 Agent](rag-api-agent-deploy.md)接口发布。`agent_name` 在同租户同场景下唯一。

[请求体](#h-ragapi-create-req) · [请求示例](#h-ragapi-create-eg) · [返回字段](#h-ragapi-create-dto) · [响应示例](#h-ragapi-create-resp) · [错误码](#h-ragapi-create-err)

<a id="请求体"></a>

<a id="h-ragapi-create-req"></a>

### 请求体

按字段组查找

-   [`agent_config`](#kb-in-agent_config)
-   [`agent_config.kb_search_configs[]`](#kb-in-agent_config--kb_search_configs)
-   [`agent_config.kb_search_configs[].rerank`](#kb-in-agent_config--kb_search_configs-array--rerank)
-   [`agent_config.hybrid_rerank`](#kb-in-agent_config--hybrid_rerank)
-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="服务配置"></a>

<a id="h-ragapi-create-config"></a>

### 服务配置

`agent_config` 的字段组成取决于 `agent_scene` 的取值：

-   **chat 场景**：`agent_policy`、`agent_model`、`enable_session_file`、`enable_refusal`、`enable_anti_leak`、`enable_rich_text`、`enable_citation`、`temperature`、`max_num_llm_calls`、`max_completion_tokens`、`session_file_max_parse_length`、`kb_search_configs`
-   **search 场景**：`agent_policy`、`enable_kb_router`、`kb_router_model`、`rerank_top_n`、`kb_search_configs`、`hybrid_rerank`

> **说明**
>
> `name`、`desc`、`knowledge_type` 等字段由系统自动从知识库回填，传入将被忽略并覆盖。

<a id="kb-in-agent_name"></a>

`agent_name`string必填

示例值 `客服知识问答助手`

Agent 名称，最长 200 字符，同租户同场景下唯一。

<a id="kb-in-agent_desc"></a>

`agent_desc`string可选

示例值 `基于产品文档的智能客服问答 Agent`

Agent 描述，最长 1000 字符。

<a id="kb-in-agent_scene"></a>

`agent_scene`string必填

示例值 `chat`

Agent 场景取值：  
1\. `chat`（知识问答）  
2\. `search`（知识检索）。

<a id="kb-in-agent_config"></a>

`agent_config`object可选

Agent 配置，不传则使用默认配置。

子字段（17）

<a id="kb-in-agent_config--agent_model"></a>

`agent_model`string可选

agent\_config.agent\_model

示例值 `qwen3.7-plus`

Agent 使用的模型名称，如 `qwen3.7-plus`、`qwen3.6-plus`。

<a id="kb-in-agent_config--agent_policy"></a>

`agent_policy`string可选

agent\_config.agent\_policy

示例值 `agentic`

Agent 策略取值：  
1\. `turbo`（极速模式）  
2\. `agentic`（智能体模式）。

<a id="kb-in-agent_config--enable_anti_leak"></a>

`enable_anti_leak`boolean可选

agent\_config.enable\_anti\_leak

示例值 `false`

是否开启防泄漏功能，`true` 或 `false`。

<a id="kb-in-agent_config--enable_citation"></a>

`enable_citation`boolean可选

agent\_config.enable\_citation

示例值 `true`

是否开启引用标注，`true` 或 `false`。

<a id="kb-in-agent_config--enable_kb_router"></a>

`enable_kb_router`boolean可选

agent\_config.enable\_kb\_router

是否启用知识库路由（search 场景），`true` 或 `false`。

<a id="kb-in-agent_config--enable_refusal"></a>

`enable_refusal`boolean可选

agent\_config.enable\_refusal

示例值 `true`

是否开启拒答功能，`true` 或 `false`。

<a id="kb-in-agent_config--enable_rich_text"></a>

`enable_rich_text`boolean可选

agent\_config.enable\_rich\_text

示例值 `false`

是否开启富文本输出，`true` 或 `false`。

<a id="kb-in-agent_config--enable_session_file"></a>

`enable_session_file`boolean可选

agent\_config.enable\_session\_file

示例值 `false`

是否开启会话文件功能，`true` 或 `false`。

<a id="kb-in-agent_config--hybrid_rerank"></a>

`hybrid_rerank`object可选

agent\_config.hybrid\_rerank

全局混排配置（search 场景）。

子字段（3）

<a id="kb-in-agent_config--hybrid_rerank--model_name"></a>

`model_name`string可选

agent\_config.hybrid\_rerank.model\_name

示例值 `qwen3.7-text-rerank`

混排模型代码。含 VL 知识库时仅限多模态模型；其他情况支持全部排序模型。

<a id="kb-in-agent_config--hybrid_rerank--rerank_mode"></a>

`rerank_mode`string可选

agent\_config.hybrid\_rerank.rerank\_mode

示例值 `qa`

混排模式取值：  
1\. `qa`  
2\. `similar`  
3\. `custom`  
非 `custom` 模式下 `rerank_instruct` 会被自动清空。

<a id="kb-in-agent_config--hybrid_rerank--rerank_instruct"></a>

`rerank_instruct`string可选

agent\_config.hybrid\_rerank.rerank\_instruct

自定义混排指令，仅在 `rerank_mode` 为 `custom` 时生效，最长 500 字符。

<a id="kb-in-agent_config--kb_router_model"></a>

`kb_router_model`string条件必填

agent\_config.kb\_router\_model

路由模型名称，`enable_kb_router` 为 `true` 时必填，须使用平台支持的路由模型。

<a id="kb-in-agent_config--kb_search_configs"></a>

`kb_search_configs`array<object>可选

agent\_config.kb\_search\_configs

知识库检索配置列表。每个知识库的 `dense_similarity_top_k` 与 `sparse_similarity_top_k` 之和必须不小于该知识库的 `rerank_top_n`，且最多为 400。

子字段（9）

<a id="kb-in-agent_config--kb_search_configs-array--rerank_top_n"></a>

`rerank_top_n`integer可选

agent\_config.kb\_search\_configs\[\].rerank\_top\_n

示例值 `5`

单个知识库重排后保留的切片数，取值范围为 1–200。

<a id="kb-in-agent_config--kb_search_configs-array--credibility_level"></a>

`credibility_level`string可选

agent\_config.kb\_search\_configs\[\].credibility\_level

示例值 `high`

知识库可信度等级取值：  
1\. `low`  
2\. `medium`  
3\. `high`  
不传时默认回填 `medium`。

<a id="kb-in-agent_config--kb_search_configs-array--dense_similarity_top_k"></a>

`dense_similarity_top_k`integer可选

agent\_config.kb\_search\_configs\[\].dense\_similarity\_top\_k

示例值 `10`

向量检索的候选切片数，取值范围为 0–200。与 `sparse_similarity_top_k` 之和必须不小于该知识库的 `rerank_top_n`，且最多为 400。

<a id="kb-in-agent_config--kb_search_configs-array--id"></a>

`id`string可选

agent\_config.kb\_search\_configs\[\].id

示例值 `pipeline-xxxxxx`

关联的知识库 Pipeline ID。

<a id="kb-in-agent_config--kb_search_configs-array--rerank"></a>

`rerank`object可选

agent\_config.kb\_search\_configs\[\].rerank

示例值 `{"model_name":"qwen3.7-text-rerank","rerank_mode":"qa"}`

重排序配置。

子字段（3）

<a id="kb-in-agent_config--kb_search_configs-array--rerank--model_name"></a>

`model_name`string可选

agent\_config.kb\_search\_configs\[\].rerank.model\_name

示例值 `qwen3.7-text-rerank`

重排序模型名称，如 `qwen3.7-text-rerank`。

<a id="kb-in-agent_config--kb_search_configs-array--rerank--rerank_instruct"></a>

`rerank_instruct`string可选

agent\_config.kb\_search\_configs\[\].rerank.rerank\_instruct

自定义重排序指令，仅在 `rerank_mode` 为 `custom` 时生效，最长 500 字符。

<a id="kb-in-agent_config--kb_search_configs-array--rerank--rerank_mode"></a>

`rerank_mode`string可选

agent\_config.kb\_search\_configs\[\].rerank.rerank\_mode

示例值 `qa`

重排序模式取值：  
1\. `qa`（问答匹配）  
2\. `similar`（相似度匹配）  
3\. `custom`（自定义指令）  
非 `custom` 模式下 `rerank_instruct` 会被自动清空。

<a id="kb-in-agent_config--kb_search_configs-array--rerank_min_score"></a>

`rerank_min_score`number可选

agent\_config.kb\_search\_configs\[\].rerank\_min\_score

示例值 `0.3`

重排序最低分数阈值，范围 \[0, 1\]，分数低于此值的切片会被过滤。search 场景下必须显式提供完整的检索配置，包括 rerank\_min\_score、rerank\_top\_n、dense\_similarity\_top\_k 和 sparse\_similarity\_top\_k；缺少时创建和发布可能成功，但实际调用会报缺参错误。

<a id="kb-in-agent_config--kb_search_configs-array--search_filters"></a>

`search_filters`array可选

agent\_config.kb\_search\_configs\[\].search\_filters

检索过滤条件，按知识库 schema 校验。

<a id="kb-in-agent_config--kb_search_configs-array--sparse_similarity_top_k"></a>

`sparse_similarity_top_k`integer可选

agent\_config.kb\_search\_configs\[\].sparse\_similarity\_top\_k

关键词检索的候选切片数，取值范围为 0–200。与 `dense_similarity_top_k` 之和必须不小于该知识库的 `rerank_top_n`，且最多为 400。

<a id="kb-in-agent_config--kb_search_configs-array--weight"></a>

`weight`number可选

agent\_config.kb\_search\_configs\[\].weight

示例值 `1`

知识库权重，默认 1。  
取值须大于 0；  
控制台知识检索服务可配置范围为 0.5～2，知识问答控制台当前不展示该参数。  
权重越大，该知识库检索结果在最终排序中优先级越高。

<a id="kb-in-agent_config--max_completion_tokens"></a>

`max_completion_tokens`integer可选

agent\_config.max\_completion\_tokens

最大生成 token 数，须大于等于 1。

<a id="kb-in-agent_config--max_num_llm_calls"></a>

`max_num_llm_calls`integer可选

agent\_config.max\_num\_llm\_calls

Agent 最大 LLM 调用次数，范围 \[1, 30\]。

<a id="kb-in-agent_config--session_file_max_parse_length"></a>

`session_file_max_parse_length`integer可选

agent\_config.session\_file\_max\_parse\_length

会话文件最大解析长度，须小于模型的 max\_context\_length。

<a id="kb-in-agent_config--temperature"></a>

`temperature`number可选

agent\_config.temperature

示例值 `0.5`

模型采样温度，取值范围 \[0, 2\]。

<a id="kb-in-agent_config--user_system_prompt"></a>

`user_system_prompt`string可选

agent\_config.user\_system\_prompt

自定义系统提示词（chat 场景），放在 agent\_config 顶层，透传不校验，长度/生效由下游运行时决定。  
注意字段名是 user\_system\_prompt 而非 system\_prompt。

<a id="kb-in-agent_config--rerank_top_n"></a>

`rerank_top_n`integer可选

agent\_config.rerank\_top\_n

示例值 `5`

检索服务（`search`）对各知识库的结果进行全局混排后保留的切片数，取值范围为 1–200。

<a id="请求示例"></a>

<a id="h-ragapi-create-eg"></a>

### 请求示例

配置 `search` 服务时，为每个知识库显式设置 `dense_similarity_top_k`、`sparse_similarity_top_k`、`rerank_top_n` 和 `rerank_min_score`。缺少参数时可能发布成功但检索失败。

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。选择服务场景，填写未使用的服务名，替换关联的知识库 ID。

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
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/app/create" \
    --data '{
      "agent_name": "客服知识问答助手",
      "agent_desc": "基于产品文档的智能客服问答 Agent",
      "agent_scene": "chat",
      "agent_config": {
        "agent_policy": "agentic",
        "agent_model": "qwen3.7-plus",
        "enable_session_file": false,
        "enable_refusal": true,
        "enable_anti_leak": false,
        "enable_rich_text": false,
        "enable_citation": true,
        "temperature": 0.5,
        "kb_search_configs": [
          {
            "id": "YOUR_INDEX_ID",
            "weight": 1,
            "credibility_level": "high",
            "dense_similarity_top_k": 10,
            "sparse_similarity_top_k": 10,
            "rerank_top_n": 5,
            "rerank_min_score": 0.3,
            "rerank": {
              "model_name": "qwen3.7-text-rerank",
              "rerank_mode": "qa"
            }
          }
        ]
      }
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "agent_name": "客服知识问答助手",
  "agent_desc": "基于产品文档的智能客服问答 Agent",
  "agent_scene": "chat",
  "agent_config": {
    "agent_policy": "agentic",
    "agent_model": "qwen3.7-plus",
    "enable_session_file": false,
    "enable_refusal": true,
    "enable_anti_leak": false,
    "enable_rich_text": false,
    "enable_citation": true,
    "temperature": 0.5,
    "kb_search_configs": [
      {
        "id": "YOUR_INDEX_ID",
        "weight": 1,
        "credibility_level": "high",
        "dense_similarity_top_k": 10,
        "sparse_similarity_top_k": 10,
        "rerank_top_n": 5,
        "rerank_min_score": 0.3,
        "rerank": {
          "model_name": "qwen3.7-text-rerank",
          "rerank_mode": "qa"
        }
      }
    ]
  }
}
```

<a id="检索"></a>

<a id="检索-h4"></a>

#### 检索

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/app/create" \
    --data '{
      "agent_name": "ProductSearch",
      "agent_scene": "search",
      "agent_config": {
        "agent_policy": "turbo",
        "enable_kb_router": false,
        "rerank_top_n": 5,
        "kb_search_configs": [
          {
            "id": "YOUR_INDEX_ID",
            "weight": 1,
            "dense_similarity_top_k": 10,
            "sparse_similarity_top_k": 10,
            "rerank_top_n": 5,
            "rerank_min_score": 0,
            "rerank": {
              "model_name": "qwen3.7-text-rerank",
              "rerank_mode": "qa"
            }
          }
        ]
      }
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "agent_name": "ProductSearch",
  "agent_scene": "search",
  "agent_config": {
    "agent_policy": "turbo",
    "enable_kb_router": false,
    "rerank_top_n": 5,
    "kb_search_configs": [
      {
        "id": "YOUR_INDEX_ID",
        "weight": 1,
        "dense_similarity_top_k": 10,
        "sparse_similarity_top_k": 10,
        "rerank_top_n": 5,
        "rerank_min_score": 0,
        "rerank": {
          "model_name": "qwen3.7-text-rerank",
          "rerank_mode": "qa"
        }
      }
    ]
  }
}
```

<a id="返回字段"></a>

<a id="h-ragapi-create-dto"></a>

## 返回字段

<a id="kb-out-request_id"></a>

`request_id`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-status_code"></a>

`status_code`integer

HTTP 状态码。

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

<a id="kb-out-data--agent_id"></a>

`agent_id`string

data.agent\_id

创建的 Agent ID。

<a id="kb-out-data--agent_name"></a>

`agent_name`string

data.agent\_name

Agent 名称。

<a id="kb-out-data--agent_version"></a>

`agent_version`string

data.agent\_version

Agent 版本号，新建时为 `beta`。

<a id="kb-out-data--agent_status"></a>

`agent_status`string

data.agent\_status

Agent 状态，新建时为 `draft`。

<a id="响应示例"></a>

<a id="h-ragapi-create-resp"></a>

### 响应示例

操作成功返回 200。

<a id="code-block"></a>

```json
{
  "request_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status_code": 200,
  "code": "Success",
  "message": "",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "agent_id": "aid-8f3a1b2c4d5e6f70",
    "agent_name": "客服知识问答助手",
    "agent_version": "beta",
    "agent_status": "draft"
  }
}
```

<a id="错误码"></a>

<a id="h-ragapi-create-err"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | 请求参数不合法，请检查参数是否完整且类型正确。 |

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
