---
source_url: https://help.aliyun.com/zh/model-studio/knowledgechat
---

# 知识问答

向知识库问答服务提问，通过 SSE 依次接收规划、工具调用和生成事件。

<a id="请求语法"></a>

<a id="section-request-syntax-title"></a>

## 请求语法

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/knowledge/chat`

先[发布问答服务](../../../application-user-guide/agent-context/knowledge-base/service/rag-knowledge-qa.md)。将 `{workspaceId}` 替换为北京地域的[业务空间 ID](../rag-api-authentication.md)，使用同一空间的 API Key。

HTTP 请求头

<a id="code-block"></a>

```text
POST /api/v2/apps/knowledge/chat HTTP/1.1
Host: {workspaceId}.cn-beijing.maas.aliyuncs.com
Authorization: Bearer <API-Key>
Content-Type: application/json
Accept: text/event-stream
```

[请求参数](#section-request-parameters-title) · [示例](#section-examples-title) · [响应参数](#section-response-parameters-title) · [文档权限](#h-ragapi-knowledge-chat-acl) · [错误码](#section-error-codes-title) · [调用限制](#section-interface-description-title)

<a id="请求参数"></a>

<a id="section-request-parameters-title"></a>

### 请求参数

按参数组查找

选择参数组，展开子字段。点按字段下方的完整路径可选中路径，再使用复制命令。

**请求体**

-   [`input`](#kb-in-input)
-   [`input.messages`](#kb-in-input--messages)
-   [`input.messages[].content`](#kb-in-input--messages-array--content)
-   [`input.messages[].content[].image_url`](#kb-in-input--messages-array--content-array--image_url)
-   [`parameters`](#kb-in-parameters)
-   [`parameters.agent_options`](#kb-in-parameters--agent_options)
-   [`parameters.agent_options.session_file_search_config`](#kb-in-parameters--agent_options--session_file_search_config)
-   [`parameters.agent_options.session_file_search_config.rerank`](#kb-in-parameters--agent_options--session_file_search_config--rerank)
-   [`parameters.agent_options.hybrid_rerank`](#kb-in-parameters--agent_options--hybrid_rerank)
-   [`parameters.agent_options.kb_search_configs`](#kb-in-parameters--agent_options--kb_search_configs)
-   [`parameters.agent_options.kb_search_configs[].search_filters`](#kb-in-parameters--agent_options--kb_search_configs-array--search_filters)
-   [`parameters.agent_options.kb_search_configs[].rerank`](#kb-in-parameters--agent_options--kb_search_configs-array--rerank)

**响应**

-   [`output`](#kb-out-output)
-   [`output.choices`](#kb-out-output--choices)
-   [`output.choices[].message`](#kb-out-output--choices-array--message)
-   [`output.choices[].message.tool_calls`](#kb-out-output--choices-array--message--tool_calls)
-   [`output.choices[].message.tool_calls[].function`](#kb-out-output--choices-array--message--tool_calls-array--function)
-   [`output.choices[].message.extra`](#kb-out-output--choices-array--message--extra)
-   [`usage`](#kb-out-usage)

<a id="kb-in-input"></a>

`input`object必填

传入本轮消息。多轮对话需包含此前的消息和工具调用记录。

示例：`{"messages":[{"role":"user","content":"什么是百炼知识库？"}]}`

子字段（2）

<a id="kb-in-input--messages"></a>

`messages`array<object>必填

input.messages

对话消息列表，DashScope 标准格式。

示例：`[{"role":"user","content":"什么是百炼知识库？"}]`

子字段（2）

<a id="kb-in-input--messages-array--role"></a>

`role`string必填

input.messages\[\].role

消息角色：`user` 或 `assistant`。

示例：user

<a id="kb-in-input--messages-array--content"></a>

`content`string | array必填

input.messages\[\].content

消息内容，支持纯文本或多模态数组。纯文本传字符串；多模态传数组，元素为 ContentPart（如 `[{"type":"text","text":"..."},{"type":"image_url","image_url":{"url":"..."}}]`）。

示例：`[{"type":"text","text":"什么是百炼知识库？"}]`

子字段（3）

<a id="kb-in-input--messages-array--content-array--type"></a>

`type`string必填

input.messages\[\].content\[\].type

多模态数组中每个元素的类型。文本用 `text`，图片用 `image_url`。

<a id="kb-in-input--messages-array--content-array--text"></a>

`text`string条件必填

input.messages\[\].content\[\].text

`type` 为 `text` 时传入的文本。

<a id="kb-in-input--messages-array--content-array--image_url"></a>

`image_url`object条件必填

input.messages\[\].content\[\].image\_url

`type` 为 `image_url` 时传入的图片信息。

子字段（1）

<a id="kb-in-input--messages-array--content-array--image_url--url"></a>

`url`string条件必填

input.messages\[\].content\[\].image\_url.url

图片的公网 URL 或 Base64 数据地址，例如 `data:image/png;base64,...`。

<a id="kb-in-input--request_id"></a>

`request_id`string可选

input.request\_id

业务侧自定义请求 ID。

<a id="kb-in-parameters"></a>

`parameters`object必填

问答服务和本次请求的生成、检索设置。

子字段（1）

<a id="kb-in-parameters--agent_options"></a>

`agent_options`object必填

parameters.agent\_options

传入问答服务 ID。需要调整本次请求时，再指定要覆盖的配置。参见[智能体参数](#section-agent-options)。

示例：`{"agent_id":"aid-xxxxxxxxxxxxxxxx"}`

子字段（29）

**服务与推理参数**

<a id="kb-in-parameters--agent_options--agent_id"></a>

`agent_id`string必填

parameters.agent\_options.agent\_id

问答服务（agent）应用 ID，在控制台知识问答页面创建并发布后获取。

示例：`aid-xxxxxxxxxxxxxxxx`

其他配置（28）

<a id="kb-in-parameters--agent_options--agent_model"></a>

`agent_model`string可选

parameters.agent\_options.agent\_model

动态切换本次问答使用的**模型**（如 `qwen3.8-max`、`qwen3.8-flash`、`qwen4-max`、`qwen3.7-plus`、`qwen3.6-plus` 等，以控制台模型列表为准）；不在支持列表内返回 HTTP 400 / `ParamValue.Error`。

示例：`qwen3.8-flash`

<a id="kb-in-parameters--agent_options--enable_thinking"></a>

`enable_thinking`boolean可选

parameters.agent\_options.enable\_thinking

是否开启**深度思考**（`enable_thinking`，思维链推理）。关闭可显著降低首包与总耗时。

示例：`false`

<a id="kb-in-parameters--agent_options--enable_temperature"></a>

`enable_temperature`boolean可选

parameters.agent\_options.enable\_temperature

是否启用自定义**采样温度**。**覆盖 `temperature` 时须同时设为 `true`**。

示例：`true`

<a id="kb-in-parameters--agent_options--temperature"></a>

`temperature`number可选

parameters.agent\_options.temperature

模型**采样温度**（`temperature`），范围 `[0.0, 2.0]`。仅在 `enable_temperature: true` 时生效；越界返回 HTTP 400 / `ParamField.Error`。

示例：`0.2`

<a id="kb-in-parameters--agent_options--enable_max_completion_tokens"></a>

`enable_max_completion_tokens`boolean可选

parameters.agent\_options.enable\_max\_completion\_tokens

是否启用最大输出 Token 限制。**覆盖 `max_completion_tokens` 时须同时设为 `true`**。

示例：`true`

<a id="kb-in-parameters--agent_options--max_completion_tokens"></a>

`max_completion_tokens`integer可选

parameters.agent\_options.max\_completion\_tokens

限制本次响应最大输出 Token 数（含思维链），须 `> 0`。仅在 `enable_max_completion_tokens: true` 时生效；`<= 0` 返回 HTTP 400 / `ParamField.Error`。

示例：`1024`

<a id="kb-in-parameters--agent_options--max_chat_token"></a>

`max_chat_token`integer可选

parameters.agent\_options.max\_chat\_token

本次对话上下文最大 Token 预算（正整数，受当前模型上下文上限约束；非正或超上限时自动回退至模型上限）。

示例：`30000`

<a id="kb-in-parameters--agent_options--max_num_llm_calls"></a>

`max_num_llm_calls`integer可选

parameters.agent\_options.max\_num\_llm\_calls

单次问答中 Agent 最多执行的模型调用轮次（正整数，上限 `30`；非正或超上限时自动按上限约束）。

示例：`10`

**生成控制开关与提示词**

<a id="kb-in-parameters--agent_options--user_system_prompt"></a>

`user_system_prompt`string可选

parameters.agent\_options.user\_system\_prompt

自定义**提示词**（角色设定、回答格式与约束等），覆盖服务提示词。

示例：`请用条目化方式简洁作答。`

<a id="kb-in-parameters--agent_options--enable_citation"></a>

`enable_citation`boolean可选

parameters.agent\_options.enable\_citation

是否开启**引用**（在回答中标注引用来源角标）。

示例：`true`

<a id="kb-in-parameters--agent_options--citation_format"></a>

`citation_format`string可选

parameters.agent\_options.citation\_format

自定义引用角标格式说明（如 `[<number>]`、`[ref_<number>]`）。

示例：`[<number>]`

<a id="kb-in-parameters--agent_options--enable_doc_url"></a>

`enable_doc_url`boolean可选

parameters.agent\_options.enable\_doc\_url

是否在回答/引用中输出来源文档链接。

示例：`false`

<a id="kb-in-parameters--agent_options--enable_rich_text"></a>

`enable_rich_text`boolean可选

parameters.agent\_options.enable\_rich\_text

是否开启**多模态回复**（回答中包含知识库图片等多模态内容）。

示例：`false`

<a id="kb-in-parameters--agent_options--enable_refusal"></a>

`enable_refusal`boolean可选

parameters.agent\_options.enable\_refusal

是否开启**拒答**（检索结果不足以回答问题时拒绝作答）。

示例：`true`

<a id="kb-in-parameters--agent_options--refusal_prompt"></a>

`refusal_prompt`string可选

parameters.agent\_options.refusal\_prompt

开启**拒答**时的自定义拒答话术。

<a id="kb-in-parameters--agent_options--enable_anti_leak"></a>

`enable_anti_leak`boolean可选

parameters.agent\_options.enable\_anti\_leak

是否开启**防泄漏**（防止知识库原文/内部信息被直接泄漏）。

示例：`false`

<a id="kb-in-parameters--agent_options--anti_leak_prompt"></a>

`anti_leak_prompt`string可选

parameters.agent\_options.anti\_leak\_prompt

开启**防泄漏**时的自定义防护回复。

<a id="kb-in-parameters--agent_options--enable_credibility"></a>

`enable_credibility`boolean可选

parameters.agent\_options.enable\_credibility

是否开启知识库**优先级**（可信度策略）。

示例：`false`

<a id="kb-in-parameters--agent_options--credibility_prompt"></a>

`credibility_prompt`string可选

parameters.agent\_options.credibility\_prompt

开启知识库**优先级**（可信度策略）时的自定义提示词。

**文件预解析配置**

<a id="kb-in-parameters--agent_options--enable_session_file"></a>

`enable_session_file`boolean可选

parameters.agent\_options.enable\_session\_file

是否开启**文件预解析**（启用临时会话文件问答能力）。

示例：`true`

<a id="kb-in-parameters--agent_options--session_files"></a>

`session_files`array<string>可选

parameters.agent\_options.session\_files

会话文件 ID 列表，最多 10 个。须在控制台开启**文件预解析**或在线传 `enable_session_file: true` 后生效；文件 ID 通过 [addFile（注册文件）](../../../_short/api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md) 接口获取。

<a id="kb-in-parameters--agent_options--session_file_parse_mode"></a>

`session_file_parse_mode`string可选

parameters.agent\_options.session\_file\_parse\_mode

**文件预解析**模式：`full_text_reference`（全文引用）或 `chunk_search`（切片检索）。

示例：`chunk_search`

<a id="kb-in-parameters--agent_options--session_file_max_parse_length"></a>

`session_file_max_parse_length`integer可选

parameters.agent\_options.session\_file\_max\_parse\_length

临时会话文件最大解析长度，须 `> 0`；`<= 0` 返回 HTTP 400 / `ParamField.Error`。

示例：`20000`

<a id="kb-in-parameters--agent_options--session_file_search_config"></a>

`session_file_search_config`object可选

parameters.agent\_options.session\_file\_search\_config

临时会话文件在**切片检索**模式下的检索配置对象。字段说明见[session\_file\_search\_config 子字段](knowledgechat.md#section-session-file-search-config)。

示例：`{"dense_similarity_top_k":50,"rerank_top_n":5}`

子字段（6）

<a id="kb-in-parameters--agent_options--session_file_search_config--weight"></a>

`weight`number可选

parameters.agent\_options.session\_file\_search\_config.weight

会话文件融合**权重**。

示例：`1.0`

<a id="kb-in-parameters--agent_options--session_file_search_config--dense_similarity_top_k"></a>

`dense_similarity_top_k`integer可选

parameters.agent\_options.session\_file\_search\_config.dense\_similarity\_top\_k

会话文件**初步向量检索 TopK**。须为非负整数。

示例：`50`

<a id="kb-in-parameters--agent_options--session_file_search_config--sparse_similarity_top_k"></a>

`sparse_similarity_top_k`integer可选

parameters.agent\_options.session\_file\_search\_config.sparse\_similarity\_top\_k

会话文件**初步关键词检索 TopK**。须为非负整数。

示例：`0`

<a id="kb-in-parameters--agent_options--session_file_search_config--rerank"></a>

`rerank`object可选

parameters.agent\_options.session\_file\_search\_config.rerank

会话文件**排序模型**配置（子字段同 `kb_search_configs[].rerank`）。字段说明见[重排模型配置](knowledgechat.md#section-rerank-settings)。

示例：`{"model_name":"qwen3-rerank","rerank_mode":"qa"}`

子字段（3）

<a id="kb-in-parameters--agent_options--session_file_search_config--rerank--model_name"></a>

`model_name`string可选

parameters.agent\_options.session\_file\_search\_config.rerank.model\_name

**排序模型**名称（如 `qwen3.7-text-rerank`、`qwen3-rerank`、`qwen3-vl-rerank` 等）。

示例：`qwen3.7-text-rerank`

<a id="kb-in-parameters--agent_options--session_file_search_config--rerank--rerank_mode"></a>

`rerank_mode`string可选

parameters.agent\_options.session\_file\_search\_config.rerank.rerank\_mode

**排序模型模式**：`qa`（问答模式）/ `similar`（相似模式）/ `custom`（自定义高级模式）。

示例：`qa`

<a id="kb-in-parameters--agent_options--session_file_search_config--rerank--rerank_instruct"></a>

`rerank_instruct`string可选

parameters.agent\_options.session\_file\_search\_config.rerank.rerank\_instruct

自定义排序指令，仅在 `rerank_mode` 为 `custom`（自定义高级模式）时生效。

<a id="kb-in-parameters--agent_options--session_file_search_config--rerank_min_score"></a>

`rerank_min_score`number可选

parameters.agent\_options.session\_file\_search\_config.rerank\_min\_score

会话文件**相似度阈值**，范围 `[0, 1]`。

示例：`0.2`

<a id="kb-in-parameters--agent_options--session_file_search_config--rerank_top_n"></a>

`rerank_top_n`integer可选

parameters.agent\_options.session\_file\_search\_config.rerank\_top\_n

会话文件**最大召回数量**（排序后保留的切片数量）。须为正整数。

示例：`5`

**混排、单库调优与缓存**

<a id="kb-in-parameters--agent_options--hybrid_rerank"></a>

`hybrid_rerank`object可选

parameters.agent\_options.hybrid\_rerank

全局多知识库**混排模型**配置对象。字段说明见[重排模型配置](knowledgechat.md#section-rerank-settings)。

示例：`{"model_name":"qwen3-rerank","rerank_mode":"qa"}`

子字段（3）

<a id="kb-in-parameters--agent_options--hybrid_rerank--model_name"></a>

`model_name`string可选

parameters.agent\_options.hybrid\_rerank.model\_name

**混排模型**名称（如 `qwen3.7-text-rerank`、`qwen3-rerank`、`qwen3-vl-rerank` 等）。

示例：`qwen3-rerank`

<a id="kb-in-parameters--agent_options--hybrid_rerank--rerank_mode"></a>

`rerank_mode`string可选

parameters.agent\_options.hybrid\_rerank.rerank\_mode

**混排模型模式**：`qa`（问答模式）/ `similar`（相似模式）/ `custom`（自定义高级模式）。

示例：`qa`

<a id="kb-in-parameters--agent_options--hybrid_rerank--rerank_instruct"></a>

`rerank_instruct`string可选

parameters.agent\_options.hybrid\_rerank.rerank\_instruct

自定义混排指令，仅在 `rerank_mode` 为 `custom`（自定义高级模式）时生效。

<a id="kb-in-parameters--agent_options--rerank_top_n"></a>

`rerank_top_n`integer可选

parameters.agent\_options.rerank\_top\_n

全局**最大召回数量**（多知识库混排后最多返回的切片总数量，正整数）。

示例：`5`

<a id="kb-in-parameters--agent_options--kb_search_configs"></a>

`kb_search_configs`array<object>可选

parameters.agent\_options.kb\_search\_configs

知识库独立配置（单库级过滤条件与检索调优配置数组），每个元素对应一个已绑定到当前问答服务的知识库。  
`search_filters` 追加收窄（AND 合并），其余开放调优字段按字段覆盖。  
字段说明见[kb\_search\_configs\[\]](knowledgechat.md#section-kb-search-configs)。

在知识库中将[切片检索标记](../rag-api-chunks/rag-api-update-chunk.md#kb-in-isDisplayedChunkContent)更新为 `false` 后，语义检索会自动排除该切片，无需修改问答服务配置。翻页和章节精读仍可能读取该切片，请勿用此标记控制访问权限。

示例：`[{"id":"kb_xxxxxxxx","rerank_top_n":3,"search_filters":[{"tags":["标签A"]}]}]`

子字段（9）

<a id="kb-in-parameters--agent_options--kb_search_configs-array--id"></a>

`id`string必填

parameters.agent\_options.kb\_search\_configs\[\].id

当前问答服务已绑定的知识库 ID。每个元素必须传入且不可重复；未绑定或重复时返回 HTTP 400 / `ParamValue.Error`。

示例：`kb_xxxxxxxx`

<a id="kb-in-parameters--agent_options--kb_search_configs-array--search_filters"></a>

`search_filters`array<object>可选

parameters.agent\_options.kb\_search\_configs\[\].search\_filters

按自定义元数据过滤时，直接使用已写入索引的字段名。例如，按字符串字段 `department` 过滤可传 `[{"department":"support"}]`。不要在外层添加 `meta`。

请求时检索过滤条件（对应控制台「标签过滤」，非结构化知识库支持 `tags`、`doc_id` 及已写入索引的自定义元数据顶层字段），每个知识库最多 20 个，超出返回 HTTP 400 / `ParamValue.Error`。  
多个条件为 AND，并与服务预设条件按 AND 合并（只能进一步收窄范围）；  
传 `[]` 或 `null` 不追加条件，也不清除服务预设条件。  
标签过滤用法见[按文档标签过滤](knowledgechat.md#section-tag-filtering)，完整过滤语法见[知识检索 API](knowledgesearch.md#section-kb-search-configs)。

示例：`[{"tags":["标签A","标签B"]}]`

子字段（4）

<a id="kb-in-parameters--agent_options--kb_search_configs-array--search_filters-array--tags"></a>

`tags`array<string>可选

parameters.agent\_options.kb\_search\_configs\[\].search\_filters\[\].tags

按文档标签过滤。用字符串数组传入标签，同一数组内命中任一标签即可。

<a id="kb-in-parameters--agent_options--kb_search_configs-array--search_filters-array--doc_id"></a>

`doc_id`string | array<string>可选

parameters.agent\_options.kb\_search\_configs\[\].search\_filters\[\].doc\_id

按文档 ID 限定检索范围。传入单个 ID 或一组 ID。

<a id="kb-in-parameters--agent_options--kb_search_configs-array--search_filters-array--_operator"></a>

`_operator`string可选

parameters.agent\_options.kb\_search\_configs\[\].search\_filters\[\].\_operator

指定组内的逻辑关系。`AND` 要求同时满足，`OR` 要求至少满足一个条件。不同分组之间仍按 `AND` 组合。

<a id="kb-in-parameters--agent_options--kb_search_configs-array--search_filters-array--_conditions"></a>

`_conditions`array<object>可选

parameters.agent\_options.kb\_search\_configs\[\].search\_filters\[\].\_conditions

组内的条件列表。要为同一个字段设置多个备选值，可将条件写在不同对象中，并在同组设置 `_operator` 为 `OR`。

<a id="kb-in-parameters--agent_options--kb_search_configs-array--dense_similarity_top_k"></a>

`dense_similarity_top_k`integer可选

parameters.agent\_options.kb\_search\_configs\[\].dense\_similarity\_top\_k

**初步向量检索 TopK**。须为非负整数。

示例：`50`

<a id="kb-in-parameters--agent_options--kb_search_configs-array--sparse_similarity_top_k"></a>

`sparse_similarity_top_k`integer可选

parameters.agent\_options.kb\_search\_configs\[\].sparse\_similarity\_top\_k

**初步关键词检索 TopK**。须为非负整数。

示例：`30`

<a id="kb-in-parameters--agent_options--kb_search_configs-array--rerank"></a>

`rerank`object可选

parameters.agent\_options.kb\_search\_configs\[\].rerank

单库**排序模型**配置（对应控制台单库「排序模型」与「排序模型模式」）。字段说明见[重排模型配置](knowledgechat.md#section-rerank-settings)。

示例：`{"model_name":"qwen3.7-text-rerank","rerank_mode":"qa"}`

子字段（3）

<a id="kb-in-parameters--agent_options--kb_search_configs-array--rerank--model_name"></a>

`model_name`string可选

parameters.agent\_options.kb\_search\_configs\[\].rerank.model\_name

**排序模型**名称（如 `qwen3.7-text-rerank`、`qwen3-rerank`、`qwen3-vl-rerank` 等）。

示例：`qwen3.7-text-rerank`

<a id="kb-in-parameters--agent_options--kb_search_configs-array--rerank--rerank_mode"></a>

`rerank_mode`string可选

parameters.agent\_options.kb\_search\_configs\[\].rerank.rerank\_mode

**排序模型模式**：`qa`（问答模式）/ `similar`（相似模式）/ `custom`（自定义高级模式）。

示例：`qa`

<a id="kb-in-parameters--agent_options--kb_search_configs-array--rerank--rerank_instruct"></a>

`rerank_instruct`string可选

parameters.agent\_options.kb\_search\_configs\[\].rerank.rerank\_instruct

自定义排序指令，仅在 `rerank_mode` 为 `custom`（自定义高级模式）时生效。

<a id="kb-in-parameters--agent_options--kb_search_configs-array--rerank_min_score"></a>

`rerank_min_score`number可选

parameters.agent\_options.kb\_search\_configs\[\].rerank\_min\_score

**相似度阈值**，范围 `[0, 1]`，低于该阈值的切片将被过滤。

示例：`0.3`

<a id="kb-in-parameters--agent_options--kb_search_configs-array--rerank_top_n"></a>

`rerank_top_n`integer可选

parameters.agent\_options.kb\_search\_configs\[\].rerank\_top\_n

单库**最大召回数量**（该知识库排序后最多保留的切片数量）。须为正整数。

示例：`5`

<a id="kb-in-parameters--agent_options--kb_search_configs-array--weight"></a>

`weight`number可选

parameters.agent\_options.kb\_search\_configs\[\].weight

多库融合时该知识库的**权重**。须大于 `0`。

示例：`1.0`

<a id="kb-in-parameters--agent_options--kb_search_configs-array--credibility_level"></a>

`credibility_level`string可选

parameters.agent\_options.kb\_search\_configs\[\].credibility\_level

知识库**优先级**（可信度等级），取值 `high`（高）/ `medium`（中）/ `low`（低）。

示例：`high`

<a id="kb-in-parameters--agent_options--enable_cache_control"></a>

`enable_cache_control`boolean可选

parameters.agent\_options.enable\_cache\_control

是否开启显式上下文缓存（KV Cache）。  
`true` 时请求打下缓存断点，前缀一致且缓存有效时确定性命中，命中部分的输入 Token 按折扣计费且首包延迟降低；  
`false`（默认）时不打断点，是否命中取决于模型侧的隐式缓存能力。  
同一请求只生效一种缓存模式。  
qwen3.8-max（当前默认）、qwen3.8-flash、qwen4-max、qwen3.7-plus、qwen3.6-plus 均支持显式缓存，其中仅 qwen3.6-plus 不支持隐式缓存。  
详见[上下文缓存](knowledgechat.md#section-context-cache-title)。

示例：`false`

<a id="kb-in-stream"></a>

`stream`boolean必填

是否开启流式输出。必须填 `true`，当前版本仅支持流式响应；填 `false` 或不填请求将失败。

示例：true

连续提问时[保留工具历史](../../../application-user-guide/agent-context/knowledge-base/service/multi-turn-chat.md)，读取流时[逐帧检查错误](../rag-api-errors.md#parse-error)。

<a id="示例"></a>

<a id="section-examples-title"></a>

### 示例

<a id="section-examples-curl"></a>

运行 cURL 命令前，设置环境变量 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `aid-xxxxxxxxxxxxxxxx` 换成问答服务 ID。响应示意仅展示一帧 SSE 事件。

命令将 SSE 事件写入标准输出。传输结束后，`--write-out` 将 HTTP 状态码和 `Content-Type` 写入标准错误。若使用的 curl 不支持 `%{stderr}`，请删除 `--write-out` 所在行。

<a id="sec-tabs"></a>

<a id="纯文本"></a>

<a id="纯文本-h4"></a>

#### 纯文本

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS -N -H @- \
    --write-out '%{stderr}\nHTTP %{http_code}\nContent-Type: %{content_type}\n' \
    -H "Content-Type: application/json" \
    -H "Accept: text/event-stream" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v2/apps/knowledge/chat" \
    --data '{
  "input": {
    "messages": [
      {
        "role": "user",
        "content": "什么是百炼知识库？"
      }
    ]
  },
  "parameters": {
    "agent_options": {
      "agent_id": "aid-xxxxxxxxxxxxxxxx"
    }
  },
  "stream": true
}'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "input": {
    "messages": [
      {
        "role": "user",
        "content": "什么是百炼知识库？"
      }
    ]
  },
  "parameters": {
    "agent_options": {
      "agent_id": "aid-xxxxxxxxxxxxxxxx"
    }
  },
  "stream": true
}
```

<a id="fig-code-group-响应示意-tab"></a>

响应示意

<a id="code-code-group-响应示意"></a>

```text
data: {"output": {"choices": [{"message": {"role": "assistant", "content": "知识库", "extra": {"group": "generating", "step": "generating"}}}]}}
```

查看 [`agent_id`](#kb-in-parameters--agent_options--agent_id) · [逐帧检查错误](#section-error-codes-title) · [Python 示例](#section-examples-python)

<a id="内容数组"></a>

<a id="内容数组-h4"></a>

#### 内容数组

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS -N -H @- \
    --write-out '%{stderr}\nHTTP %{http_code}\nContent-Type: %{content_type}\n' \
    -H "Content-Type: application/json" \
    -H "Accept: text/event-stream" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v2/apps/knowledge/chat" \
    --data '{
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "text",
            "text": "什么是百炼知识库？"
          }
        ]
      }
    ]
  },
  "parameters": {
    "agent_options": {
      "agent_id": "aid-xxxxxxxxxxxxxxxx"
    }
  },
  "stream": true
}'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "input": {
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "text",
            "text": "什么是百炼知识库？"
          }
        ]
      }
    ]
  },
  "parameters": {
    "agent_options": {
      "agent_id": "aid-xxxxxxxxxxxxxxxx"
    }
  },
  "stream": true
}
```

<a id="fig-code-group-2-响应示意-tab"></a>

响应示意

<a id="code-code-group-2-响应示意"></a>

```text
data: {"output": {"choices": [{"message": {"role": "assistant", "content": "知识库", "extra": {"group": "generating", "step": "generating"}}}]}}
```

查看 [`messages[].content`](#kb-in-input--messages-array--content) · [逐帧检查错误](#section-error-codes-title) · [Python 示例](#section-examples-python)

请求体包含 `input`、`parameters` 和 `stream`。将问答服务 ID 填入 `parameters.agent_options.agent_id`。

<a id="接口说明"></a>

<a id="section-interface-description-title"></a>

## 接口说明

-   **权限要求**：调用本接口需提供阿里云百炼 API Key 及业务空间。在控制台 [API Key 页面](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)及[业务空间管理](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)获取。
-   **调用方式**：HTTP REST，`POST` + `application/json`。Base URL 为 `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，其中 `{workspaceId}` 为业务空间 ID。
-   **前置条件**：调用前须在百炼控制台 [知识问答服务页面](https://bailian.console.aliyun.com/cn-beijing/rag/qa/list) 创建并发布知识问答服务，获取应用 ID（`agent_id`），否则报 Agent 未发布。
-   **多轮上下文**：平台不保存对话状态，每次请求需传入完整 `messages` 历史。建议限制历史长度（如最近 10 轮），避免超出模型上下文窗口。响应不返回 `session_id`。
-   **流式要求**：`stream` 必须为 `true`，当前版本仅支持流式响应；若为 `false` 或为空将导致请求失败。
-   **临时文件**：在控制台开启文件预解析，或在本次请求中设置 `enable_session_file: true` 后，可通过 `parameters.agent_options.session_files` 临时传入最多 10 个文件。若本次请求未启用文件预解析，`session_files` 不生效。文件 ID 通过[添加文件](../../../_short/api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md)接口获取。
-   **限流**：按实例绑定的知识库（pipeline）维度限流；绑定多个知识库时，取其中最低并发能力。标准版固定为 1 QPS（每 10 秒最多 10 次请求）；旗舰版和企业版均可配置 1–200 RCU，1 RCU = 50 QPS。触发限流返回 HTTP 429，错误码 `THROTTLING.pipelineQPSLimit`，请稍后重试。完整规则见[限流](../rag-api-rate-limits.md)。

<a id="在线参数干预"></a>

<a id="section-online-param-override"></a>

## 在线参数干预

无需修改和重新发布控制台配置，即可在单次请求的 `parameters.agent_options` 中动态覆盖模型推理、生成控制开关、提示词、文件预解析配置以及单库检索调优参数。

| 参数类型 | 合并规则 | 说明 |
| --- | --- | --- |
| **顶层开放字段**（模型、推理参数、生成控制开关、提示词、文件预解析配置、混排模型等） | **覆盖（本次请求优先）** | 优先级：**本次请求显式传入（非 `null`） > 服务已发布配置 > 平台默认值**。未传时沿用服务配置。 |
| **单库检索调优字段**（`kb_search_configs[]` 内除 `id`、`search_filters` 外的开放调优字段） | **按字段覆盖** | 按已绑定知识库 `id` 精确匹配后覆盖对应字段；未提及的知识库或未传的字段自动保留服务配置，非开放字段静默忽略。 |
| **单库过滤条件**（`kb_search_configs[].search_filters`） | **追加收窄（AND 合并）** | 在服务预设过滤条件基础上追加本次过滤条件，只能收窄范围；传入 `[]` 或 `null` 不会清空服务预设过滤条件。 |

> **说明**
>
> -   **安全边界**：`kb_search_configs[].id` 必须属于当前问答服务已绑定的知识库，不可在线新增未绑定知识库，且同一请求中不可重复；任一知识库配置校验不通过时，本次请求整体返回 HTTP 400 / `ParamValue.Error`，不会部分生效。
> -   **空值（`null`）约定**：如需沿用已发布服务配置，请**直接省略对应字段，不要传 `null`**。布尔开关字段（如 `enable_thinking`、`enable_temperature` 等）、提示词字符串及 `max_num_llm_calls` / `max_chat_token` 传入 `null` 会触发 HTTP 400 / `ParamField.Error`；其余可选字段（如 `agent_model`、`temperature`、`max_completion_tokens`、`hybrid_rerank`、`rerank_top_n`、`session_file_*`、`kb_search_configs`）传 `null` 视为未传、沿用服务配置。
> -   **开关联动**：在线修改 `temperature` 或 `max_completion_tokens` 时，必须同时传入 `enable_temperature: true` 或 `enable_max_completion_tokens: true`，单独传数值不会生效。

支持在线干预的完整字段清单与约束见下方[智能体参数](#section-agent-options)中的 `parameters.agent_options` 参数表。

<a id="智能体参数"></a>

<a id="section-agent-options"></a>

### 智能体参数

在 [agent\_options](#kb-in-parameters--agent_options) 中指定 `agent_id`。以下示例只覆盖本次请求使用的配置。

> **说明**
>
> 以下可选字段未传时均默认沿用已发布服务配置。**如需沿用服务配置，请直接省略对应字段，不要传 `null`**（布尔开关、提示词字符串及 `max_chat_token` / `max_num_llm_calls` 传 `null` 会触发 HTTP 400 / `ParamField.Error`）。

<a id="在线干预模型-推理参数与单库检索调优"></a>

### 在线干预模型、推理参数与单库检索调优

<a id="code-block-2"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/knowledge/chat" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{
    "input": {
      "messages": [
        {"role": "user", "content": "总结 2026 年差旅报销标准"}
      ]
    },
    "parameters": {
      "agent_options": {
        "agent_id": "aid-xxxxxxxxxxxxxxxx",
        "agent_model": "qwen3.8-flash",
        "enable_thinking": false,
        "enable_temperature": true,
        "temperature": 0.1,
        "enable_max_completion_tokens": true,
        "max_completion_tokens": 512,
        "user_system_prompt": "请使用简洁的条目化 Markdown 回复。",
        "enable_citation": true,
        "rerank_top_n": 5,
        "kb_search_configs": [
          {
            "id": "kb_xxxxxxxx",
            "dense_similarity_top_k": 30,
            "rerank_min_score": 0.3,
            "rerank_top_n": 3,
            "search_filters": [
              {"tags": ["2026版", "财务制度"]}
            ]
          }
        ]
      }
    },
    "stream": true
  }'
```

<a id="session-file-search-config-子字段"></a>

<a id="section-session-file-search-config"></a>

### `session_file_search_config` 子字段

针对本次会话上传的文件，使用[会话文件检索配置](#kb-in-parameters--agent_options--session_file_search_config)设置召回数量、重排模型和权重。仅在切片检索模式下生效。

<a id="kb-search-configs-元素-知识库独立配置"></a>

<a id="section-kb-search-configs"></a>

### `kb_search_configs[]` 元素（知识库独立配置）

每个[知识库配置](#kb-in-parameters--agent_options--kb_search_configs)都要指定服务已绑定的知识库 ID。要按标签缩小范围，传入该库的 [search\_filters](#kb-in-parameters--agent_options--kb_search_configs-array--search_filters)。

<a id="重排模型配置"></a>

<a id="section-rerank-settings"></a>

### 重排模型配置

同时检索多个库时，可用 [hybrid\_rerank](#kb-in-parameters--agent_options--hybrid_rerank) 混排结果。单独设置某个库的排序模型时，展开对应知识库的 [rerank](#kb-in-parameters--agent_options--kb_search_configs-array--rerank)。

<a id="按文档标签过滤"></a>

<a id="section-tag-filtering"></a>

### 按文档标签过滤

在 `parameters.agent_options.kb_search_configs` 中为指定知识库传入 `search_filters`，可在问答时按文档标签动态收窄检索范围。

每个过滤条件为 JSON 对象。文档标签过滤使用 `tags` 字符串数组，其他配置字段见 [`kb_search_configs[]`](#section-kb-search-configs)。

以下仅展示 `parameters` 片段，`input` 和 `stream` 按完整示例传入。将 `agent_id` 替换为问答服务 ID，`id` 替换为该服务已绑定的知识库 ID：

<a id="code-block-3"></a>

```json
{
  "parameters": {
    "agent_options": {
      "agent_id": "aid-xxxxxxxxxxxxxxxx",
      "kb_search_configs": [
        {
          "id": "kb_xxxxxxxx",
          "search_filters": [
            {"tags": ["标签A", "标签B"]}
          ]
        }
      ]
    }
  }
}
```

> **说明**
>
> -   `search_filters` 必须放在 `kb_search_configs` 元素内，不能放在请求顶层；顶层传入会被忽略。`id` 对应的知识库未绑定到当前问答服务时，请求返回 HTTP 400，错误码为 `ParamValue.Error`。
> -   向量检索支持 `tags`、`doc_id` 及已写入索引的自定义元数据字段（自定义元数据直接将字段名作为条件对象顶层键传入，无需包裹在字面 `meta` 键下；完整过滤语法见[知识检索 API](knowledgesearch.md#section-kb-search-configs)）。`tags` 的值必须为数组，不能传入标量；标量在底层检索时会校验失败导致无召回结果，不能依赖问答入口同步报错发现该问题。每个知识库的 `search_filters` 最多包含 20 个过滤条件。
> -   同一条件中的多个标签为 OR 关系，切片命中任意一个标签即可通过；多个过滤条件之间为 AND 关系。例如，`[{"tags": ["标签A", "标签B"]}]` 表示命中任意一个标签，`[{"tags": ["标签A"]}, {"tags": ["标签B"]}]` 表示同时包含两个标签。
> -   问答服务中预设的过滤条件与本次 chat 请求传入的过滤条件按 AND 关系共同生效，请求时条件只能进一步收窄检索范围。预设条件可通过控制台或 Agent 创建、更新 API 配置。请求时传入 `search_filters: []` 或 `search_filters: null` 等同于不追加条件，不会清除服务预设条件。

<a id="响应参数"></a>

<a id="section-response-parameters-title"></a>

## 响应参数

**顶层字段**

<a id="kb-out-output"></a>

`output`object

模型输出。

子字段（2）

<a id="kb-out-output--request_id"></a>

`request_id`string

output.request\_id

业务侧自定义请求 ID（与请求 `input.request_id` 对应）。

<a id="kb-out-output--choices"></a>

`choices`array<object>

output.choices

模型输出信息，长度恒为 1。结构见下文。

子字段（2）

<a id="kb-out-output--choices-array--message"></a>

`message`object

output.choices\[\].message

一条消息，包含模型回复的内容、工具调用信息和当前所处阶段。

子字段（9）

<a id="kb-out-output--choices-array--message--role"></a>

`role`string

output.choices\[\].message.role

角色：`user`、`assistant`、`tool`。

<a id="kb-out-output--choices-array--message--content"></a>

`content`string | array

output.choices\[\].message.content

生成内容/工具返回内容。`planning` 阶段为规划文本流，`generating` 阶段为回答文本流，边界帧可为空字符串。也可是多模态数组。

<a id="kb-out-output--choices-array--message--id"></a>

`id`string

output.choices\[\].message.id

本次 run 的唯一 ID（如 `run--xxxx`），同一轮内不变。

<a id="kb-out-output--choices-array--message--type"></a>

`type`string

output.choices\[\].message.type

消息类型：`ai`（assistant 帧，含思考/planning/生成）、`tool`（工具返回帧）。

<a id="kb-out-output--choices-array--message--tool_calls"></a>

`tool_calls`array<object>

output.choices\[\].message.tool\_calls

本次消息中的工具调用。通过 `id` 与工具返回的消息关联。

子字段（4）

<a id="kb-out-output--choices-array--message--tool_calls-array--index"></a>

`index`integer

output.choices\[\].message.tool\_calls\[\].index

工具调用序号，从 0 开始。并行调用时用它区分同一帧中的工具。

<a id="kb-out-output--choices-array--message--tool_calls-array--id"></a>

`id`string

output.choices\[\].message.tool\_calls\[\].id

调用 ID，对应后续工具消息的 `tool_call_id`。

<a id="kb-out-output--choices-array--message--tool_calls-array--type"></a>

`type`string

output.choices\[\].message.tool\_calls\[\].type

工具类型，取值为 `function`。

<a id="kb-out-output--choices-array--message--tool_calls-array--function"></a>

`function`object

output.choices\[\].message.tool\_calls\[\].function

被调用的函数及其参数。

子字段（2）

<a id="kb-out-output--choices-array--message--tool_calls-array--function--name"></a>

`name`string

output.choices\[\].message.tool\_calls\[\].function.name

函数名称。

<a id="kb-out-output--choices-array--message--tool_calls-array--function--arguments"></a>

`arguments`string

output.choices\[\].message.tool\_calls\[\].function.arguments

函数参数，以 JSON 字符串返回。解析外层响应后，再解析此字符串获取参数对象。

<a id="kb-out-output--choices-array--message--tool_call_id"></a>

`tool_call_id`string

output.choices\[\].message.tool\_call\_id

工具返回帧：对应 `tool_calls[].id`，用于关联触发帧与返回帧。

<a id="kb-out-output--choices-array--message--additional_kwargs"></a>

`additional_kwargs`object

output.choices\[\].message.additional\_kwargs

附加参数。assistant 帧为 `{}`；tool 帧携带 `extra_json`，为工具返回的结构化结果（检索类工具为 `docs` 切片数组）。

<a id="kb-out-output--choices-array--message--extra"></a>

`extra`object

output.choices\[\].message.extra

当前事件的执行阶段、步骤和状态变化。

子字段（3）

<a id="kb-out-output--choices-array--message--extra--group"></a>

`group`string

output.choices\[\].message.extra.group

大阶段：`planning`（规划阶段，包含开始和结束事件）、`generating`（生成阶段，包含开始和结束事件）。工具调用时大阶段还是 `planning`，只是细分步骤变成 `tool_calling`。

<a id="kb-out-output--choices-array--message--extra--step"></a>

`step`string

output.choices\[\].message.extra.step

当前步骤：`planning`、`tool_calling`、`generating`。`step_change` 有时可能不返回，建议以 `step` 为准。

<a id="kb-out-output--choices-array--message--extra--step_change"></a>

`step_change`string

output.choices\[\].message.extra.step\_change

步骤变化事件：`plan_start` / `plan_end` / `tool_calling` / `tool_return` / `generation_start` / `generation_end`，或空（进行中）。空包时可能不存在。

<a id="kb-out-output--choices-array--message--response_metadata"></a>

`response_metadata`object

output.choices\[\].message.response\_metadata

请求模型调用详细信息。边界帧携带 `agent_name`、`request_id`，有时含 `model_name`、`finish_reason`；普通片段为 `{}`。

<a id="kb-out-output--choices-array--finish_reason"></a>

`finish_reason`string

output.choices\[\].finish\_reason

生成结束原因，仅尾包输出 `stop`；流式片段为 `""`。

<a id="kb-out-code"></a>

`code`string

状态码，成功为 `200`。

<a id="kb-out-message"></a>

`message`string

状态信息，成功为 `Success`。

<a id="kb-out-request_id"></a>

`request_id`string

请求 ID（DashScope 平台级，全流不变）。

<a id="kb-out-usage"></a>

`usage`object

用量统计（`input_tokens` / `output_tokens` / `total_tokens` / `cached_tokens`）。仅出现在 `tool_calling` 与 `generation_end` 等结算帧，普通流式片段不携带。`cached_tokens` 为本次请求命中上下文缓存的输入 tokens，是多轮模型调用的累计值，开启方式见[上下文缓存](knowledgechat.md#section-context-cache-title)。

子字段（4）

<a id="kb-out-usage--input_tokens"></a>

`input_tokens`integer

usage.input\_tokens

输入 Token 数。

<a id="kb-out-usage--output_tokens"></a>

`output_tokens`integer

usage.output\_tokens

输出 Token 数。

<a id="kb-out-usage--total_tokens"></a>

`total_tokens`integer

usage.total\_tokens

总 Token 数。

<a id="kb-out-usage--cached_tokens"></a>

`cached_tokens`integer

usage.cached\_tokens

命中上下文缓存的输入 Token 数，按本次请求中的多次模型调用累计。以终结帧为准。

SSE 生成阶段（单帧结构示意）

<a id="code-block-4"></a>

```text
data: {"output": {"choices": [{"message": {"role": "assistant", "content": "知识库", "extra": {"group": "generating", "step": "generating"}}}]}}
```

按事件边界读取数据。即使 HTTP 状态为 200，也要[检查流中的错误](#section-error-codes-title)。

<a id="python"></a>

<a id="section-examples-python"></a>

### Python

将 `{workspaceId}` 替换为业务空间 ID，将 `aid-xxxxxxxxxxxxxxxx` 替换为已发布的问答服务 ID。示例打印非空响应行。

<a id="code-block-5"></a>

```python
import os
import requests

resp = requests.post(
    "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/knowledge/chat",
    headers={
        "Authorization": f"Bearer {os.getenv('DASHSCOPE_API_KEY')}",
        "Content-Type": "application/json",
        "Accept": "text/event-stream",
    },
    json={
        "input": {
            "messages": [
                {"role": "user", "content": [{"type": "text", "text": "什么是百炼知识库？"}]}
            ]
        },
        "parameters": {
            "agent_options": {
                "agent_id": "aid-xxxxxxxxxxxxxxxx"
            }
        },
        "stream": True,
    },
    stream=True,
)
for line in resp.iter_lines():
    if line:
        print(line.decode())
```

**执行阶段（group）**

| group | 说明 |
| --- | --- |
| planning | 规划中，包含 start 和 end 事件。 |
| generating | 生成中，包含 start 和 end 事件。 |

**当前步骤（step）**

| step | 说明 |
| --- | --- |
| planning | 规划中。 |
| tool\_calling | 工具调用中（此时 `group` 仍为 `planning`）。 |
| generating | 生成中。 |

**步骤变化事件（step\_change）**

| step | step\_change | 事件 | 说明 |
| --- | --- | --- | --- |
| planning | plan\_start | 开始规划 | `step` 变为 `planning`，后续 `content` 为规划内容。 |
| planning | 空 | 规划中 | `content` 为规划文本流。 |
| planning | plan\_end | 结束规划 | `step` 即将变化，事件发生时仍为 `planning`。 |
| tool\_calling | tool\_calling | 工具调用 | 抛出完整 `tool_calls`（含工具名与参数），携带本轮 `usage`。 |
| tool\_calling | tool\_return | 工具返回 | `role` 为 `tool`，`content` 为返回摘要，`additional_kwargs.extra_json` 为结构化返回（检索类即 `docs`）。 |
| generating | generation\_start | 开始生成 | 后续 `content` 为最终回答文本流。 |
| generating | 空 | 生成中 | `content` 为回答文本流。 |
| generating | generation\_end | 结束生成 | `finish_reason` 为 `stop`，携带最终 `usage`。 |

**工具清单**

模型在工具调用阶段会从以下工具里选用，工具名放在 `tool_calls[].function.name`。`arguments` 是一段 JSON 字符串，需要再解析一次才能拿到具体参数；工具的返回结果放在 `tool_return` 帧的 `additional_kwargs.extra_json.docs` 里。

| function.name | 工具 | arguments | 返回 docs\[\] |
| --- | --- | --- | --- |
| semantic\_search | 知识库搜索 | {"query", "target\_ids"} | 命中切片数组，含正文与多维得分。 |
| obtain\_file | 获取文件完整内容 | {"file\_id", "max\_tokens"} | 文件级信息（含 Markdown 预签 URL），全文在 `message.content`。 |
| execute\_sql | 执行 SQL 查询（NL2SQL） | {"sql", "knowledge\_base\_id"} | SQL 结果行，每行 = `_citation_index` + 查询列字段。 |
| section\_browse | 章节检索 | {"knowledge\_base\_id", "file\_id", "section\_path"} | 章节预览（前 300 字）。 |
| section\_peruse | 章节精读 | {"knowledge\_base\_id", "file\_id", "section\_path", "max\_tokens"} | 章节完整内容。 |

> **说明**
>
> `max_tokens`（`obtain_file` / `section_peruse`）为字符串形式的数字，如 `"989482"`。`target_ids` / `knowledge_base_id` 即知识库（pipeline）ID；`section_path` 由`>` 分隔层级，例如：`开放接口文档>接口调用说明`。一次请求中多个工具可串联调用（如 `semantic_search` 定位文件 → `obtain_file` 取全文）。

<a id="上下文缓存"></a>

<a id="section-context-cache-title"></a>

## 上下文缓存

问答链路已适配模型侧的上下文缓存（KV Cache）：多轮对话与多轮工具调用中请求前缀保持稳定，命中部分的输入 Token 按折扣价计费，且首包延迟降低。缓存分为隐式、显式两种模式，**同一请求只生效一种**：

|  | 隐式缓存 | 显式缓存 |
| --- | --- | --- |
| 如何启用 | 模型支持则默认生效，无需配置，也无法关闭 | 请求中传 `enable_cache_control: true` |
| 命中确定性 | 不确定，由系统自动识别公共前缀 | 确定性命中（前缀一致即命中） |
| 创建缓存计费 | 输入单价 100%（无额外开销） | 输入单价 125% |
| 命中缓存计费 | 输入单价 20% | 输入单价 10% |
| 缓存有效期 | 不确定，系统定期清理 | 5 分钟，每次命中后重置 |
| 最小可缓存长度 | 1024 Token | 1024 Token |

> **说明**
>
> 计费比例与有效期以百炼官方文档[上下文缓存](../../../model-user-guide/model-experience/text-generation-model/context-cache.md)、[显式缓存最佳实践](../../../model-user-guide/use-cases/explicit-cache-guide.md)及控制台账单为准。

<a id="开启显式缓存"></a>

<a id="section-context-cache-enable-explicit"></a>

### 开启显式缓存

在 `parameters.agent_options` 中增加 `enable_cache_control` 即可，默认 `false`，其余参数保持不变：

启用缓存

<a id="code-block-6"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/knowledge/chat" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "messages": [
        {"role": "user", "content": "这几款酒的产区分别是什么？"}
      ]
    },
    "parameters": {
      "agent_options": {
        "agent_id": "aid-xxxxxxxxxxxxxxxx",
        "enable_cache_control": true
      }
    },
    "stream": true
  }'
```

<a id="模型支持"></a>

<a id="section-context-cache-model-support"></a>

### 模型支持

两种缓存的模型支持范围不同。默认使用服务已配置的模型，也支持通过 `parameters.agent_options.agent_model` 在线切换，能用哪种缓存取决于本次请求实际使用的模型：

| 模型 | 显式缓存 | 隐式缓存 |
| --- | --- | --- |
| qwen3.8-max（当前默认） | 支持 | 支持 |
| qwen3.8-flash | 支持 | 支持 |
| qwen4-max | 支持 | 支持 |
| qwen3.7-plus | 支持 | 支持 |
| qwen3.6-plus | 支持 | 不支持 |

> **警告**
>
> 可选模型中仅 qwen3.6-plus **不支持隐式缓存**：服务运行在该模型上时，不传 `enable_cache_control` 没有任何缓存生效，`cached_tokens` 会一直为 0，这是模型侧能力限制而非接口异常。要获得缓存收益（降本 + 降首包延迟）需开启显式缓存；服务运行在其他模型上时，不开启仍可使用隐式缓存，但不保证命中。模型支持列表以[显式缓存官方文档](../../../model-user-guide/use-cases/explicit-cache-guide.md)的“支持的模型”章节为准。

<a id="适用场景"></a>

<a id="section-context-cache-scenarios"></a>

### 适用场景

缓存收益分两类场景，**单请求内的收益比跨请求更稳定、更显著**。

**强烈推荐：单请求内多次检索与思考**。一次提问触发多轮工具调用（多次 `semantic_search` / `execute_sql` / 章节浏览 + 中间思考）时，缓存断点会随每轮新增的工具结果向后移动，上一轮的完整上下文（含检索结果）成为下一轮的稳定前缀。问题越复杂、检索轮次越多、检索结果越长，复用空间通常越大。这类收益不依赖跨请求的前缀稳定性；显式缓存命中仍需满足前缀一致、最小长度和有效期要求。

**推荐：跨请求复用**：

| 场景 | 原因 |
| --- | --- |
| 多轮连续对话 | 从第二轮起可命中上一轮的完整历史前缀，对话越长收益越大 |
| 长 System Prompt / 大表结构场景 | 结构化知识库的表结构会拼进 system prompt，体积大且会话内稳定，是理想的缓存内容 |
| 同一份长文档 / 会话文件的反复追问 | 稳定前缀占比高，一次创建多次命中 |
| 对延迟敏感、要求命中确定性的业务 | 显式缓存是确定性命中，不受后端资源调度影响 |

成本盈亏判断：对于同一段缓存前缀，显式缓存首次写入按输入单价的 125% 计费，后续命中按 10% 计费。一次创建后完整复用一次，合计为 135%，低于两次不用缓存的 200%；整个请求的节省仍取决于实际创建和命中的 Token 数。

**不建议开启（开了也没收益，甚至更贵）**：

| 场景 | 原因 |
| --- | --- |
| 一次性单轮短问答 | 仅触发缓存创建而无法命中，缓存创建按输入单价的 125% 计费，且未获得后续命中优惠 |
| 前缀不足 1024 Token | 达不到最小缓存长度，不会产生缓存 |
| 请求间隔超过 5 分钟的低频调用 | 显式缓存 5 分钟过期，下次请求必然重新创建 |
| 多模态文档场景的跨请求复用 | 图片内容块参与前缀计算，跨请求容易因图片块变化而缓存失效；此类场景建议仅关注单次请求内的缓存收益 |
| 每次会话都换知识库 / 换问答服务配置 | 前缀（含表结构、知识库信息）不同，无法复用 |

> **说明**
>
> 上述“不建议”仅指显式缓存的投入产出比不理想。若服务运行在 qwen3.6-plus 上（不支持隐式缓存），不开启 `enable_cache_control` 不会回退到隐式缓存，而是完全不启用缓存。若这些场景仍希望获得缓存收益，可在评估成本后按需开启。

<a id="查看缓存命中"></a>

<a id="section-context-cache-observe"></a>

### 查看缓存命中

响应终结帧 `usage` 中的 `cached_tokens` 即本次请求命中缓存的输入 Token 数：

<a id="code-block-7"></a>

```json
{
  "usage": {
    "input_tokens": 12345,
    "output_tokens": 678,
    "total_tokens": 13023,
    "cached_tokens": 9800
  }
}
```

-   `cached_tokens` 是本次请求内**多轮模型调用的累计值**；
-   首次创建缓存时无命中属正常，但同一请求内后续的工具调用可复用前轮前缀，因此会话首次请求的累计值也可能大于 0；
-   后续轮次能否命中取决于模型能力、缓存有效期和前缀稳定性。观察实际 `cached_tokens`，不保证第二轮起必然大于 0 或持续增长；
-   也可在百炼控制台「模型监控」查看 `cache_tokens` 指标，或在「账单详情」中按 `cache` 筛选核对。

<a id="注意事项"></a>

<a id="section-context-cache-notes"></a>

### 注意事项

1.  **两种缓存互斥**：设置 `enable_cache_control: true` 后，服务仅使用显式缓存。qwen3.6-plus 不支持隐式缓存。如果使用该模型且未开启显式缓存，服务不会使用缓存。
2.  **首轮无命中是正常的**：任何缓存首次都需要先创建，`cached_tokens=0` 不代表功能异常。
3.  **显式缓存 5 分钟有效期**：每次命中会重置为 5 分钟；用户长时间不发问，下一次请求会重新创建缓存。
4.  **工具定义变化会导致缓存失效**：工具定义作为 system prompt 的一部分参与缓存计算。结构化知识库携带 `search_filters` 时会屏蔽 `execute_sql` 工具——同一会话中 filter 时有时无会改变工具列表，进而导致 system 前缀无法命中。建议同一会话内保持 `kb_search_configs` 稳定。
5.  **前缀必须逐字节稳定**：修改知识库绑定、变更问答服务配置（如自定义指令、会话文件开关），或在多轮会话中通过在线参数干预频繁切换 `agent_model`、`user_system_prompt`、`kb_search_configs` 等，都会改变前缀，缓存需重新创建。建议在同一开启显式缓存的多轮会话内保持这些参数稳定。
6.  **多模态场景跨请求命中不稳定**：带图片输入时图片内容块参与前缀计算，跨请求前缀容易不一致导致缓存失效；这类场景的收益主要来自单请求内的多轮检索，不应按跨请求命中来估算。
7.  **超长多轮存在回溯上限**：缓存匹配从断点向前回溯最多 20 个 content 块，单轮产生大量消息（多次工具调用 + 图片块）的极端情况下可能超出回溯范围而无法命中。
8.  **缓存按账号与模型隔离**：不同账号之间、同账号不同模型之间的缓存均不共享。
9.  **`input_tokens` ≠ 创建 + 命中**：后端会在提示词之后追加少量 Token（通常 10 以内），计入总输入但不计入缓存统计。

<a id="验证缓存效果"></a>

<a id="section-context-cache-verify"></a>

### 验证缓存效果

1.  在请求中加上 `enable_cache_control: true`，用一个会触发多轮检索的复杂问题跑一次，观察终结帧 `cached_tokens` 是否大于 0；
2.  再用同一会话连续追问 2-3 轮（间隔控制在 5 分钟内），观察 `cached_tokens` 是否随历史增长而增大，并对比首包延迟；
3.  与不传该参数的同样请求做 A/B 对比，记录两组实际 `cached_tokens`、首包延迟和账单。当前默认模型 qwen3.8-max 支持隐式缓存，不传该参数的基线也可能命中，不应预设为 0。结合「适用场景」中的判断条件决定是否常态开启。

<a id="企业版知识库-acl"></a>

<a id="h-ragapi-knowledge-chat-acl"></a>

## 企业版知识库 ACL

企业版知识库（`enterprise-pro`）支持文档级权限过滤，适用于绑定企业版知识库的单库或多库问答服务。通过可选请求头 `X-DashScope-Rag-IdentityTags` 传入用户身份标签，值为 JSON 数组字符串，例如 `["u:dtalk:10086","d:dtalk:4521"]`。对企业版知识库，Agent 在问答过程中每次检索都按同一身份过滤。检索召回、引用（citations）、工具输出（tool outputs）与生成内容（generated content）均在 ACL 过滤保障范围内，无权文档不会进入模型上下文或泄露到上述任一环节。

-   身份标签必须由业务服务端构造并注入，不能由终端拼接。
-   单次请求最多传入 100 个身份标签，单个标签最长 512 个字符。
-   对企业版知识库，不传身份标签时按公开身份处理，只能命中公开文档。
-   问答服务仅绑定非企业版知识库时，传入身份标签会返回 `AclNotEnabled`。
-   **多规格混绑**：同一问答服务同时绑定企业版与标准版或旗舰版知识库时，系统按知识库规格区分处理。仅企业版知识库执行 ACL 过滤，标准版或旗舰版知识库不执行过滤，其资料仍可能返回。如需全范围严格按身份隔离，请勿混绑非企业版知识库。

将 `{workspaceId}` 替换为业务空间 ID，`parameters.agent_options.agent_id` 替换为已发布的问答服务 ID。以下示例以钉钉用户 `10086` 和所属部门 `4521` 的身份发起问答，使用 `-N` 逐帧查看 SSE 响应：

详见[企业版知识库 ACL](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-acl.md)和[ACL 端到端实践](../../../application-user-guide/agent-context/knowledge-base/best-practices/acl-best-practice.md)。

传入身份标签

<a id="code-block-8"></a>

```bash
curl -N -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/knowledge/chat" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -H 'X-DashScope-Rag-IdentityTags: ["u:dtalk:10086","d:dtalk:4521"]' \
  -d '{
    "input": {
      "messages": [{"role": "user", "content": "项目报销由谁审批？"}]
    },
    "parameters": {
      "agent_options": {"agent_id": "aid-xxxxxxxxxxxxxxxx"}
    },
    "stream": true
  }'
```

<a id="错误码"></a>

<a id="section-error-codes-title"></a>

## 错误码

设置 `stream=true` 时，先检查 HTTP 状态和 `Content-Type`。即使收到 HTTP 400，也要读取响应体以区分服务不存在和服务尚未发布。

-   `text/event-stream`：应用层错误帧包含 `event: error`。解析 `data:` 后的 JSON，读取 `code`，并保留返回的 `message` 和 `request_id`。
-   `application/json`：网关可能在建立事件流前拒绝请求。按[错误判断](../rag-api-errors.md#parse-error)解析 JSON 响应体。

每个 SSE 事件以空行结束（使用 LF 时，最后一行以 `\n\n` 结尾）。以下是问答服务尚未发布时的错误帧节选。

<a id="code-block-9"></a>

```text
event: error
data: {"code":"AgentApp.NotPublished"}
```

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `ParamField.Error` | 字段类型不匹配或超出范围，例如 `temperature` 不在 `[0.0, 2.0]`、`max_completion_tokens <= 0`、`session_file_max_parse_length <= 0`，或向布尔开关、提示词等非空字段传入了 `null`。 |
| 400 | `ParamValue.Error` | 请求参数业务校验失败，例如 `agent_model` 不在支持列表、知识库未绑定到当前问答服务、`kb_search_configs[].id` 重复、单库调优字段值非法，或单个知识库的 `search_filters` 超过 20 个过滤条件。 |
| 401 | InvalidApiKey | 鉴权失败，API Key 无效或缺失。 |
| 400 | AgentApp.NotFound | 找不到问答服务。核对 agent\_id 和业务空间。 |
| 400 | AgentApp.NotPublished | 问答服务尚未发布。先发布服务，再使用该服务的 agent\_id 调用。 |
| 500 | InternalError | 服务内部错误。请稍后重试。 |
