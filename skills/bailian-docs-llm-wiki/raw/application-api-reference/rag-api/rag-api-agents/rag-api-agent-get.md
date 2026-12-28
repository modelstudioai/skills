---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-agent-get
---

# 查询 Agent 详情

获取 Agent 完整信息，支持指定版本。

<a id="请求"></a>

<a id="h-ragapi-get-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/app/get`

<a id="h-ragapi-get-prereq"></a>

用同一业务空间的 ID 和百炼 API Key [配置 Knowledge API 鉴权](../rag-api-authentication.md)。本接口为读操作，仅需 API Key。

查询指定 Agent 的详细信息，包括名称、描述、场景、状态以及各版本的配置详情。可通过 `agent_version` 指定版本号查询特定版本，不传则返回所有版本。

> **说明**
>
> 不支持传 `"release"` 作为 `agent_version`。

[请求体](#h-ragapi-get-req) · [请求示例](#h-ragapi-get-eg) · [返回字段](#h-ragapi-get-dto) · [响应示例](#h-ragapi-get-resp) · [错误码](#h-ragapi-get-err)

<a id="请求体"></a>

<a id="h-ragapi-get-req"></a>

### 请求体

按字段组查找

-   [`data`](#kb-out-data)
-   [`data.agent_details[]`](#kb-out-data--agent_details)
-   [`data.agent_details[].agent_config`](#kb-out-data--agent_details-array--agent_config)
-   [`data.agent_details[].agent_config.kb_search_configs[]`](#kb-out-data--agent_details-array--agent_config--kb_search_configs)
-   [`data.agent_details[].agent_config.kb_search_configs[].rerank`](#kb-out-data--agent_details-array--agent_config--kb_search_configs-array--rerank)
-   [`data.agent_details[].agent_config.hybrid_rerank`](#kb-out-data--agent_details-array--agent_config--hybrid_rerank)

点按完整路径选中后即可复制。

<a id="kb-in-agent_id"></a>

`agent_id`string必填

示例值 `aid-8f3a1b2c4d5e6f70`

Agent ID。

<a id="kb-in-agent_version"></a>

`agent_version`string可选

示例值 `beta`

传 `"beta"` 查询草稿，传正式版本号字符串（如 `"1"`）查询已发布的版本。省略时返回所有版本。

<a id="请求示例"></a>

<a id="h-ragapi-get-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/app/get" \
    --data '{
      "agent_id": "YOUR_AGENT_ID",
      "agent_version": "beta"
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "agent_id": "YOUR_AGENT_ID",
  "agent_version": "beta"
}
```

<a id="返回字段"></a>

<a id="h-ragapi-get-dto"></a>

## 返回字段

在 `data.agent_details[]` 中按 `agent_version` 找到目标版本，读取同一项中的 `agent_config`。例如，首次发布后，省略版本号可同时查到 `"1"` 和 `"beta"`，请勿按数组位置区分正式版和草稿。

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

子字段（8）

<a id="kb-out-data--agent_id"></a>

`agent_id`string

data.agent\_id

Agent ID。

<a id="kb-out-data--agent_name"></a>

`agent_name`string

data.agent\_name

Agent 名称。

<a id="kb-out-data--agent_desc"></a>

`agent_desc`string

data.agent\_desc

Agent 描述。

<a id="kb-out-data--agent_scene"></a>

`agent_scene`string

data.agent\_scene

Agent 场景：`chat` 或 `search`。

<a id="kb-out-data--agent_status"></a>

`agent_status`string

data.agent\_status

Agent 状态。

<a id="kb-out-data--create_time"></a>

`create_time`string

data.create\_time

创建时间（ISO 8601 格式）。

<a id="kb-out-data--modify_time"></a>

`modify_time`string

data.modify\_time

修改时间（ISO 8601 格式）。

<a id="kb-out-data--agent_details"></a>

`agent_details`array<object>

data.agent\_details

版本详情列表。省略 `agent_version` 时返回所有版本。

子字段（5）

<a id="kb-out-data--agent_details-array--agent_version"></a>

`agent_version`string

data.agent\_details\[\].agent\_version

草稿为 `"beta"`，正式版本为数字字符串，如 `"1"`、`"2"`。

<a id="kb-out-data--agent_details-array--agent_version_desc"></a>

`agent_version_desc`string

data.agent\_details\[\].agent\_version\_desc

版本描述。

<a id="kb-out-data--agent_details-array--publish_time"></a>

`publish_time`string

data.agent\_details\[\].publish\_time

发布时间（ISO 8601 格式），beta 版本无此字段。

<a id="kb-out-data--agent_details-array--agent_config"></a>

`agent_config`object

data.agent\_details\[\].agent\_config

Agent 配置。

子字段（23）

<a id="kb-out-data--agent_details-array--agent_config--agent_model"></a>

`agent_model`string

data.agent\_details\[\].agent\_config.agent\_model

Agent 使用的模型名称，如 `qwen3.7-plus`、`qwen3.6-plus`。

<a id="kb-out-data--agent_details-array--agent_config--agent_policy"></a>

`agent_policy`string

data.agent\_details\[\].agent\_config.agent\_policy

Agent 策略：`turbo`（极速模式）或 `agentic`（智能体模式）。

<a id="kb-out-data--agent_details-array--agent_config--enable_anti_leak"></a>

`enable_anti_leak`boolean

data.agent\_details\[\].agent\_config.enable\_anti\_leak

是否开启防泄漏功能，`true` 或 `false`。

<a id="kb-out-data--agent_details-array--agent_config--enable_citation"></a>

`enable_citation`boolean

data.agent\_details\[\].agent\_config.enable\_citation

是否开启引用标注，`true` 或 `false`。

<a id="kb-out-data--agent_details-array--agent_config--enable_refusal"></a>

`enable_refusal`boolean

data.agent\_details\[\].agent\_config.enable\_refusal

是否开启拒答功能，`true` 或 `false`。

<a id="kb-out-data--agent_details-array--agent_config--enable_rich_text"></a>

`enable_rich_text`boolean

data.agent\_details\[\].agent\_config.enable\_rich\_text

是否开启富文本输出，`true` 或 `false`。

<a id="kb-out-data--agent_details-array--agent_config--enable_session_file"></a>

`enable_session_file`boolean

data.agent\_details\[\].agent\_config.enable\_session\_file

是否开启会话文件功能，`true` 或 `false`。

<a id="kb-out-data--agent_details-array--agent_config--hybrid_rerank"></a>

`hybrid_rerank`object

data.agent\_details\[\].agent\_config.hybrid\_rerank

全局混排配置（search 场景）。

子字段（3）

<a id="kb-out-data--agent_details-array--agent_config--hybrid_rerank--model_name"></a>

`model_name`string

data.agent\_details\[\].agent\_config.hybrid\_rerank.model\_name

混排模型代码，如 `qwen3.7-text-rerank`。含 VL 知识库时仅限多模态模型；其他情况支持全部排序模型。

<a id="kb-out-data--agent_details-array--agent_config--hybrid_rerank--rerank_mode"></a>

`rerank_mode`string

data.agent\_details\[\].agent\_config.hybrid\_rerank.rerank\_mode

混排模式：`qa`、`similar` 或 `custom`。非 `custom` 模式下 `rerank_instruct` 会被自动清空。

<a id="kb-out-data--agent_details-array--agent_config--hybrid_rerank--rerank_instruct"></a>

`rerank_instruct`string

data.agent\_details\[\].agent\_config.hybrid\_rerank.rerank\_instruct

自定义混排指令，仅在 `rerank_mode` 为 `custom` 时生效，最长 500 字符。

<a id="kb-out-data--agent_details-array--agent_config--kb_search_configs"></a>

`kb_search_configs`array<object>

data.agent\_details\[\].agent\_config.kb\_search\_configs

知识库检索配置列表。每个知识库的 `dense_similarity_top_k` 与 `sparse_similarity_top_k` 之和必须不小于该知识库的 `rerank_top_n`，且最多为 400。

子字段（12）

<a id="kb-out-data--agent_details-array--agent_config--kb_search_configs-array--rerank_top_n"></a>

`rerank_top_n`integer

data.agent\_details\[\].agent\_config.kb\_search\_configs\[\].rerank\_top\_n

单个知识库重排后保留的切片数，取值范围为 1–200。

<a id="kb-out-data--agent_details-array--agent_config--kb_search_configs-array--credibility_level"></a>

`credibility_level`string

data.agent\_details\[\].agent\_config.kb\_search\_configs\[\].credibility\_level

知识库可信度等级：`low`、`medium`、`high`。不传时默认回填 `medium`。

<a id="kb-out-data--agent_details-array--agent_config--kb_search_configs-array--dense_similarity_top_k"></a>

`dense_similarity_top_k`integer

data.agent\_details\[\].agent\_config.kb\_search\_configs\[\].dense\_similarity\_top\_k

向量检索的候选切片数，取值范围为 0–200。与 `sparse_similarity_top_k` 之和必须不小于该知识库的 `rerank_top_n`，且最多为 400。

<a id="kb-out-data--agent_details-array--agent_config--kb_search_configs-array--id"></a>

`id`string

data.agent\_details\[\].agent\_config.kb\_search\_configs\[\].id

关联的知识库 Pipeline ID。

<a id="kb-out-data--agent_details-array--agent_config--kb_search_configs-array--rerank"></a>

`rerank`object

data.agent\_details\[\].agent\_config.kb\_search\_configs\[\].rerank

重排序配置。

子字段（3）

<a id="kb-out-data--agent_details-array--agent_config--kb_search_configs-array--rerank--model_name"></a>

`model_name`string

data.agent\_details\[\].agent\_config.kb\_search\_configs\[\].rerank.model\_name

重排序模型名称，如 `qwen3.7-text-rerank`。

<a id="kb-out-data--agent_details-array--agent_config--kb_search_configs-array--rerank--rerank_instruct"></a>

`rerank_instruct`string

data.agent\_details\[\].agent\_config.kb\_search\_configs\[\].rerank.rerank\_instruct

自定义重排序指令，仅在 `rerank_mode` 为 `custom` 时生效，最长 500 字符。

<a id="kb-out-data--agent_details-array--agent_config--kb_search_configs-array--rerank--rerank_mode"></a>

`rerank_mode`string

data.agent\_details\[\].agent\_config.kb\_search\_configs\[\].rerank.rerank\_mode

重排序模式：`qa`（问答匹配）、`similar`（相似度匹配）或 `custom`（自定义指令）。非 `custom` 模式下 `rerank_instruct` 会被自动清空。

<a id="kb-out-data--agent_details-array--agent_config--kb_search_configs-array--rerank_min_score"></a>

`rerank_min_score`number

data.agent\_details\[\].agent\_config.kb\_search\_configs\[\].rerank\_min\_score

重排序最低分数阈值，范围 \[0, 1\]，分数低于此值的切片会被过滤。

<a id="kb-out-data--agent_details-array--agent_config--kb_search_configs-array--search_filters"></a>

`search_filters`array

data.agent\_details\[\].agent\_config.kb\_search\_configs\[\].search\_filters

检索过滤条件，按知识库 schema 校验。

<a id="kb-out-data--agent_details-array--agent_config--kb_search_configs-array--sparse_similarity_top_k"></a>

`sparse_similarity_top_k`integer

data.agent\_details\[\].agent\_config.kb\_search\_configs\[\].sparse\_similarity\_top\_k

关键词检索的候选切片数，取值范围为 0–200。与 `dense_similarity_top_k` 之和必须不小于该知识库的 `rerank_top_n`，且最多为 400。

<a id="kb-out-data--agent_details-array--agent_config--kb_search_configs-array--weight"></a>

`weight`number

data.agent\_details\[\].agent\_config.kb\_search\_configs\[\].weight

知识库权重。

<a id="kb-out-data--agent_details-array--agent_config--kb_search_configs-array--name"></a>

`name`string

data.agent\_details\[\].agent\_config.kb\_search\_configs\[\].name

知识库名称。

<a id="kb-out-data--agent_details-array--agent_config--kb_search_configs-array--desc"></a>

`desc`string

data.agent\_details\[\].agent\_config.kb\_search\_configs\[\].desc

知识库描述。

<a id="kb-out-data--agent_details-array--agent_config--kb_search_configs-array--enable_rewrite"></a>

`enable_rewrite`boolean

data.agent\_details\[\].agent\_config.kb\_search\_configs\[\].enable\_rewrite

该知识库是否开启查询改写。

<a id="kb-out-data--agent_details-array--agent_config--max_completion_tokens"></a>

`max_completion_tokens`integer

data.agent\_details\[\].agent\_config.max\_completion\_tokens

最大生成 token 数，须大于等于 1。

<a id="kb-out-data--agent_details-array--agent_config--max_num_llm_calls"></a>

`max_num_llm_calls`integer

data.agent\_details\[\].agent\_config.max\_num\_llm\_calls

Agent 最大 LLM 调用次数，范围 \[1, 30\]。

<a id="kb-out-data--agent_details-array--agent_config--session_file_max_parse_length"></a>

`session_file_max_parse_length`integer

data.agent\_details\[\].agent\_config.session\_file\_max\_parse\_length

会话文件最大解析长度，须小于模型的 max\_context\_length。

<a id="kb-out-data--agent_details-array--agent_config--temperature"></a>

`temperature`number

data.agent\_details\[\].agent\_config.temperature

模型采样温度，取值范围 \[0, 2\]。

<a id="kb-out-data--agent_details-array--agent_config--user_system_prompt"></a>

`user_system_prompt`string

data.agent\_details\[\].agent\_config.user\_system\_prompt

自定义系统提示词（chat 场景），放在 agent\_config 顶层，透传不校验，长度/生效由下游运行时决定。注意字段名是 user\_system\_prompt 而非 system\_prompt。

<a id="kb-out-data--agent_details-array--agent_config--anti_leak_prompt"></a>

`anti_leak_prompt`string

data.agent\_details\[\].agent\_config.anti\_leak\_prompt

防泄漏提示词。

<a id="kb-out-data--agent_details-array--agent_config--refusal_prompt"></a>

`refusal_prompt`string

data.agent\_details\[\].agent\_config.refusal\_prompt

拒答提示词。

<a id="kb-out-data--agent_details-array--agent_config--credibility_prompt"></a>

`credibility_prompt`string

data.agent\_details\[\].agent\_config.credibility\_prompt

可信度提示词。

<a id="kb-out-data--agent_details-array--agent_config--enable_thinking"></a>

`enable_thinking`boolean

data.agent\_details\[\].agent\_config.enable\_thinking

是否开启思考过程。

<a id="kb-out-data--agent_details-array--agent_config--enable_temperature"></a>

`enable_temperature`boolean

data.agent\_details\[\].agent\_config.enable\_temperature

是否启用自定义温度参数。

<a id="kb-out-data--agent_details-array--agent_config--enable_credibility"></a>

`enable_credibility`boolean

data.agent\_details\[\].agent\_config.enable\_credibility

是否开启可信度校验。

<a id="kb-out-data--agent_details-array--agent_config--enable_max_completion_tokens"></a>

`enable_max_completion_tokens`boolean

data.agent\_details\[\].agent\_config.enable\_max\_completion\_tokens

是否启用最大输出 token 限制。

<a id="kb-out-data--agent_details-array--agent_config--session_file_parse_mode"></a>

`session_file_parse_mode`string

data.agent\_details\[\].agent\_config.session\_file\_parse\_mode

会话文件解析模式。

<a id="kb-out-data--agent_details-array--agent_config--rerank_top_n"></a>

`rerank_top_n`integer

data.agent\_details\[\].agent\_config.rerank\_top\_n

检索服务（`search`）对各知识库的结果进行全局混排后保留的切片数，取值范围为 1–200。

<a id="kb-out-data--agent_details-array--publish_user"></a>

`publish_user`string

data.agent\_details\[\].publish\_user

发布人。

<a id="响应示例"></a>

<a id="h-ragapi-get-resp"></a>

### 响应示例

操作成功返回 200。

<a id="code-block"></a>

```json
{
  "request_id": "f6a7b8c9-d0e1-2345-fabc-456789012345",
  "status_code": 200,
  "code": "Success",
  "message": "",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "agent_id": "aid-8f3a1b2c4d5e6f70",
    "agent_name": "客服知识问答助手",
    "agent_desc": "基于产品文档的智能客服问答 Agent",
    "agent_scene": "chat",
    "agent_status": "deployed",
    "create_time": "2026-07-10T14:30:00",
    "modify_time": "2026-07-15T09:15:00",
    "agent_details": [
      {
        "agent_version": "beta",
        "agent_version_desc": "草稿版本",
        "publish_time": null,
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
              "id": "pipeline-xxxxxx",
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
    ]
  }
}
```

<a id="错误码"></a>

<a id="h-ragapi-get-err"></a>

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
