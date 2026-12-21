---
source_url: https://help.aliyun.com/zh/model-studio/knowledgechat
---

# 知识问答

基于知识库的智能问答接口，通过 SSE 流式输出，依次返回规划、工具调用、生成三个阶段。

先[发布问答服务](../../../application-user-guide/agent-context/knowledge-base/service/rag-knowledge-qa.md)。连续提问时[保留工具历史](../../../application-user-guide/agent-context/knowledge-base/service/multi-turn-chat.md)，读取流时[逐帧检查错误](../rag-api-errors.md#parse-error)。

<a id="接口说明"></a>

<a id="section-interface-description-title"></a>

## 接口说明

-   **权限要求**：调用本接口需提供阿里云百炼 API Key及业务空间。在控制台 [API Key 页面](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)及[业务空间管理](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)获取。
-   **调用方式**：HTTP REST，`POST` + `application/json`。Base URL 为 `https://{workspaceId}.cn-beijing.maas.aliyuncs.com`，其中 `{workspaceId}` 为业务空间 ID。
-   **前置条件**：调用前须在百炼控制台 [知识问答服务页面](https://bailian.console.aliyun.com/cn-beijing/rag/qa/list) 创建并发布知识问答服务，获取应用 ID（`agent_id`），否则报 Agent 未发布。
-   **多轮上下文**：平台不保存对话状态，每次请求需传入完整 `messages` 历史。建议限制历史长度（如最近 10 轮），避免超出模型上下文窗口。响应不返回 `session_id`。
-   **流式要求**：`stream` 必须为 `true`，当前版本仅支持流式响应；若为 `false` 或为空将导致请求失败。
-   **临时文件**：在控制台开启文件预解析，或在本次请求中设置 `enable_session_file: true` 后，可通过 `parameters.agent_options.session_files` 临时传入最多 10 个文件。若本次请求未启用文件预解析，`session_files` 不生效。文件 ID 通过[添加文件](../../../_short/api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md)接口获取。
-   **限流**：按实例绑定的知识库（pipeline）维度限流；绑定多个知识库时，取其中最低并发能力。标准版固定为 1 QPS（每 10 秒最多 10 次请求）；旗舰版和企业版均可配置 1–200 RCU，1 RCU = 50 QPS。触发限流返回 HTTP 429，错误码 `THROTTLING.pipelineQPSLimit`，请稍后重试。完整规则见[限流](../rag-api-rate-limits.md)。

<a id="请求语法"></a>

<a id="section-request-syntax-title"></a>

## 请求语法

<a id="code-block"></a>

```text
POST /api/v2/apps/knowledge/chat HTTP/1.1
Host: {workspaceId}.cn-beijing.maas.aliyuncs.com
Authorization: Bearer <API-Key>
Content-Type: application/json
Accept: text/event-stream
```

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

<a id="请求参数"></a>

<a id="section-request-parameters-title"></a>

## 请求参数

请求体为 `input` / `parameters` / `stream` 三部分。嵌套字段在下表中以缩进表示层级。

| 名称 | 类型 | 必填 | 描述 | 示例 |
| --- | --- | --- | --- | --- |
| input | object | 是 | 输入参数。 | `{"messages":[{"role":"user","content":"什么是百炼知识库？"}]}` |
| input.messages | array<object> | 是 | 对话消息列表，DashScope 标准格式。 | `[{"role":"user","content":"什么是百炼知识库？"}]` |
| messages\[\].role | string | 是 | 消息角色：`user` 或 `assistant`。 | user |
| messages\[\].content | string\\\|array | 是 | 消息内容，支持纯文本或多模态数组。纯文本传字符串；多模态传数组，元素为 ContentPart（如 `[{"type":"text","text":"..."},{"type":"image_url","image_url":{"url":"..."}}]`）。 | `[{"type":"text","text":"什么是百炼知识库？"}]` |
| input.request\_id | string | 否 | 业务侧自定义请求 ID。 |  |
| parameters | object | 是 | 配置参数字段。 |  |
| `parameters.agent_options` | `object` | 是 | 问答服务配置。详见[智能体参数](knowledgechat.md#section-agent-options)。 | `{"agent_id":"aid-xxxxxxxxxxxxxxxx"}` |
| stream | boolean | 是 | 是否开启流式输出。必须填 `true`，当前版本仅支持流式响应；填 `false` 或不填请求将失败。 | true |

<a id="智能体参数"></a>

<a id="section-agent-options"></a>

### 智能体参数

在 `parameters.agent_options` 中传入以下字段。

> **说明**
>
> 以下可选字段未传时均默认沿用已发布服务配置。**如需沿用服务配置，请直接省略对应字段，不要传 `null`**（布尔开关、提示词字符串及 `max_chat_token` / `max_num_llm_calls` 传 `null` 会触发 HTTP 400 / `ParamField.Error`）。

**服务与推理参数**

| 名称 | 类型 | 必填 | 描述 | 示例 |
| --- | --- | --- | --- | --- |
| `agent_id` | `string` | 是 | 问答服务（agent）应用 ID，在控制台知识问答页面创建并发布后获取。 | `aid-xxxxxxxxxxxxxxxx` |
| `agent_model` | `string` | 否 | 动态切换本次问答使用的**模型**（如 `qwen3.8-max`、`qwen3.8-flash`、`qwen4-max`、`qwen3.7-plus`、`qwen3.6-plus` 等，以控制台模型列表为准）；不在支持列表内返回 HTTP 400 / `ParamValue.Error`。 | `qwen3.8-flash` |
| `enable_thinking` | `boolean` | 否 | 是否开启**深度思考**（`enable_thinking`，思维链推理）。关闭可显著降低首包与总耗时。 | `false` |
| `enable_temperature` | `boolean` | 否 | 是否启用自定义**采样温度**。**覆盖 `temperature` 时须同时设为 `true`**。 | `true` |
| `temperature` | `number` | 否 | 模型**采样温度**（`temperature`），范围 `[0.0, 2.0]`。仅在 `enable_temperature: true` 时生效；越界返回 HTTP 400 / `ParamField.Error`。 | `0.2` |
| `enable_max_completion_tokens` | `boolean` | 否 | 是否启用最大输出 Token 限制。**覆盖 `max_completion_tokens` 时须同时设为 `true`**。 | `true` |
| `max_completion_tokens` | `integer` | 否 | 限制本次响应最大输出 Token 数（含思维链），须 `> 0`。仅在 `enable_max_completion_tokens: true` 时生效；`<= 0` 返回 HTTP 400 / `ParamField.Error`。 | `1024` |
| `max_chat_token` | `integer` | 否 | 本次对话上下文最大 Token 预算（正整数，受当前模型上下文上限约束；非正或超上限时自动回退至模型上限）。 | `30000` |
| `max_num_llm_calls` | `integer` | 否 | 单次问答中 Agent 最多执行的模型调用轮次（正整数，上限 `30`；非正或超上限时自动按上限约束）。 | `10` |

**生成控制开关与提示词**

| 名称 | 类型 | 必填 | 描述 | 示例 |
| --- | --- | --- | --- | --- |
| `user_system_prompt` | `string` | 否 | 自定义**提示词**（角色设定、回答格式与约束等），覆盖服务提示词。 | `请用条目化方式简洁作答。` |
| `enable_citation` | `boolean` | 否 | 是否开启**引用**（在回答中标注引用来源角标）。 | `true` |
| `citation_format` | `string` | 否 | 自定义引用角标格式说明（如 `[<number>]`、`[ref_<number>]`）。 | `[<number>]` |
| `enable_doc_url` | `boolean` | 否 | 是否在回答/引用中输出来源文档链接。 | `false` |
| `enable_rich_text` | `boolean` | 否 | 是否开启**多模态回复**（回答中包含知识库图片等多模态内容）。 | `false` |
| `enable_refusal` | `boolean` | 否 | 是否开启**拒答**（检索结果不足以回答问题时拒绝作答）。 | `true` |
| `refusal_prompt` | `string` | 否 | 开启**拒答**时的自定义拒答话术。 | — |
| `enable_anti_leak` | `boolean` | 否 | 是否开启**防泄漏**（防止知识库原文/内部信息被直接泄漏）。 | `false` |
| `anti_leak_prompt` | `string` | 否 | 开启**防泄漏**时的自定义防护回复。 | — |
| `enable_credibility` | `boolean` | 否 | 是否开启知识库**优先级**（可信度策略）。 | `false` |
| `credibility_prompt` | `string` | 否 | 开启知识库**优先级**（可信度策略）时的自定义提示词。 | — |

**文件预解析配置**

| 名称 | 类型 | 必填 | 描述 | 示例 |
| --- | --- | --- | --- | --- |
| `enable_session_file` | `boolean` | 否 | 是否开启**文件预解析**（启用临时会话文件问答能力）。 | `true` |
| `session_files` | `array<string>` | 否 | 会话文件 ID 列表，最多 10 个。须在控制台开启**文件预解析**或在线传 `enable_session_file: true` 后生效；文件 ID 通过 [addFile（注册文件）](../../../_short/api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md) 接口获取。 | — |
| `session_file_parse_mode` | `string` | 否 | **文件预解析**模式：`full_text_reference`（全文引用）或 `chunk_search`（切片检索）。 | `chunk_search` |
| `session_file_max_parse_length` | `integer` | 否 | 临时会话文件最大解析长度，须 `> 0`；`<= 0` 返回 HTTP 400 / `ParamField.Error`。 | `20000` |
| `session_file_search_config` | `object` | 否 | 临时会话文件在**切片检索**模式下的检索配置对象。字段说明见[session\_file\_search\_config 子字段](knowledgechat.md#section-session-file-search-config)。 | `{"dense_similarity_top_k":50,"rerank_top_n":5}` |

**混排、单库调优与缓存**

| 名称 | 类型 | 必填 | 描述 | 示例 |
| --- | --- | --- | --- | --- |
| `hybrid_rerank` | `object` | 否 | 全局多知识库**混排模型**配置对象。字段说明见[重排模型配置](knowledgechat.md#section-rerank-settings)。 | `{"model_name":"qwen3-rerank","rerank_mode":"qa"}` |
| `rerank_top_n` | `integer` | 否 | 全局**最大召回数量**（多知识库混排后最多返回的切片总数量，正整数）。 | `5` |
| `kb_search_configs` | `array<object>` | 否 | 知识库独立配置（单库级过滤条件与检索调优配置数组），每个元素对应一个已绑定到当前问答服务的知识库。<br>`search_filters` 追加收窄（AND 合并），其余开放调优字段按字段覆盖。<br>字段说明见[kb\_search\_configs\[\]](knowledgechat.md#section-kb-search-configs)。 | `[{"id":"kb_xxxxxxxx","rerank_top_n":3,"search_filters":[{"tags":["标签A"]}]}]` |
| `enable_cache_control` | `boolean` | 否 | 是否开启显式上下文缓存（KV Cache）。<br>`true` 时请求打下缓存断点，前缀一致且缓存有效时确定性命中，命中部分的输入 Token 按折扣计费且首包延迟降低；<br>`false`（默认）时不打断点，是否命中取决于模型侧的隐式缓存能力。<br>同一请求只生效一种缓存模式。<br>qwen3.8-max（当前默认）、qwen3.8-flash、qwen4-max、qwen3.7-plus、qwen3.6-plus 均支持显式缓存，其中仅 qwen3.6-plus 不支持隐式缓存。<br>详见[上下文缓存](knowledgechat.md#section-context-cache-title)。 | `false` |

<a id="session-file-search-config-子字段"></a>

<a id="section-session-file-search-config"></a>

### `session_file_search_config` 子字段

| 名称 | 类型 | 必填 | 描述 | 示例 |
| --- | --- | --- | --- | --- |
| `weight` | `number` | 否 | 会话文件融合**权重**。 | `1.0` |
| `dense_similarity_top_k` | `integer` | 否 | 会话文件**初步向量检索 TopK**。须为非负整数。 | `50` |
| `sparse_similarity_top_k` | `integer` | 否 | 会话文件**初步关键词检索 TopK**。须为非负整数。 | `0` |
| `rerank` | `object` | 否 | 会话文件**排序模型**配置（子字段同 `kb_search_configs[].rerank`）。字段说明见[重排模型配置](knowledgechat.md#section-rerank-settings)。 | `{"model_name":"qwen3-rerank","rerank_mode":"qa"}` |
| `rerank_min_score` | `number` | 否 | 会话文件**相似度阈值**，范围 `[0, 1]`。 | `0.2` |
| `rerank_top_n` | `integer` | 否 | 会话文件**最大召回数量**（排序后保留的切片数量）。须为正整数。 | `5` |

<a id="kb-search-configs-元素-知识库独立配置"></a>

<a id="section-kb-search-configs"></a>

### `kb_search_configs[]` 元素（知识库独立配置）

| 名称 | 类型 | 必填 | 描述 | 示例 |
| --- | --- | --- | --- | --- |
| `id` | `string` | 是 | 当前问答服务已绑定的知识库 ID。每个元素必须传入且不可重复；未绑定或重复时返回 HTTP 400 / `ParamValue.Error`。 | `kb_xxxxxxxx` |
| `search_filters` | `array<object>` | 否 | 请求时检索过滤条件（对应控制台「标签过滤」，非结构化知识库支持 `tags`、`doc_id` 及已写入索引的自定义元数据顶层字段），每个知识库最多 20 个，超出返回 HTTP 400 / `ParamValue.Error`。<br>多个条件为 AND，并与服务预设条件按 AND 合并（只能进一步收窄范围）；<br>传 `[]` 或 `null` 不追加条件，也不清除服务预设条件。<br>标签过滤用法见[按文档标签过滤](knowledgechat.md#section-tag-filtering)，完整过滤语法见[知识检索 API](knowledgesearch.md#section-kb-search-configs)。 | `[{"tags":["标签A","标签B"]}]` |
| `dense_similarity_top_k` | `integer` | 否 | **初步向量检索 TopK**。须为非负整数。 | `50` |
| `sparse_similarity_top_k` | `integer` | 否 | **初步关键词检索 TopK**。须为非负整数。 | `30` |
| `rerank` | `object` | 否 | 单库**排序模型**配置（对应控制台单库「排序模型」与「排序模型模式」）。字段说明见[重排模型配置](knowledgechat.md#section-rerank-settings)。 | `{"model_name":"qwen3.7-text-rerank","rerank_mode":"qa"}` |
| `rerank_min_score` | `number` | 否 | **相似度阈值**，范围 `[0, 1]`，低于该阈值的切片将被过滤。 | `0.3` |
| `rerank_top_n` | `integer` | 否 | 单库**最大召回数量**（该知识库排序后最多保留的切片数量）。须为正整数。 | `5` |
| `weight` | `number` | 否 | 多库融合时该知识库的**权重**。须大于 `0`。 | `1.0` |
| `credibility_level` | `string` | 否 | 知识库**优先级**（可信度等级），取值 `high`（高）/ `medium`（中）/ `low`（低）。 | `high` |

<a id="重排模型配置"></a>

<a id="section-rerank-settings"></a>

### 重排模型配置

**`parameters.agent_options.hybrid_rerank` 子字段（全局多库「混排模型」）**

| 名称 | 类型 | 必填 | 描述 | 示例 |
| --- | --- | --- | --- | --- |
| `model_name` | `string` | 否 | **混排模型**名称（如 `qwen3.7-text-rerank`、`qwen3-rerank`、`qwen3-vl-rerank` 等）。 | `qwen3-rerank` |
| `rerank_mode` | `string` | 否 | **混排模型模式**：`qa`（问答模式）/ `similar`（相似模式）/ `custom`（自定义高级模式）。 | `qa` |
| `rerank_instruct` | `string` | 否 | 自定义混排指令，仅在 `rerank_mode` 为 `custom`（自定义高级模式）时生效。 | — |

**`parameters.agent_options.kb_search_configs[].rerank` 子字段（单库「排序模型」，`session_file_search_config.rerank` 同构）**

| 名称 | 类型 | 必填 | 描述 | 示例 |
| --- | --- | --- | --- | --- |
| `model_name` | `string` | 否 | **排序模型**名称（如 `qwen3.7-text-rerank`、`qwen3-rerank`、`qwen3-vl-rerank` 等）。 | `qwen3.7-text-rerank` |
| `rerank_mode` | `string` | 否 | **排序模型模式**：`qa`（问答模式）/ `similar`（相似模式）/ `custom`（自定义高级模式）。 | `qa` |
| `rerank_instruct` | `string` | 否 | 自定义排序指令，仅在 `rerank_mode` 为 `custom`（自定义高级模式）时生效。 | — |

<a id="按文档标签过滤"></a>

<a id="section-tag-filtering"></a>

### 按文档标签过滤

在 `parameters.agent_options.kb_search_configs` 中为指定知识库传入 `search_filters`，可在问答时按文档标签动态收窄检索范围。

每个过滤条件为 JSON 对象。文档标签过滤使用 `tags` 字符串数组，其他配置字段见 [`kb_search_configs[]`](#section-kb-search-configs)。

以下仅展示 `parameters` 片段，`input` 和 `stream` 按完整示例传入。将 `agent_id` 替换为问答服务 ID，`id` 替换为该服务已绑定的知识库 ID：

<a id="code-block-2"></a>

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

| 名称 | 类型 | 描述 |
| --- | --- | --- |
| output | object | 模型输出。 |
| output.request\_id | string | 业务侧自定义请求 ID（与请求 `input.request_id` 对应）。 |
| output.choices | array<object> | 模型输出信息，长度恒为 1。结构见下表。 |
| code | string | 状态码，成功为 `200`。 |
| message | string | 状态信息，成功为 `Success`。 |
| request\_id | string | 请求 ID（DashScope 平台级，全流不变）。 |
| usage | object | 用量统计（`input_tokens` / `output_tokens` / `total_tokens` / `cached_tokens`）。仅出现在 `tool_calling` 与 `generation_end` 等结算帧，普通流式片段不携带。`cached_tokens` 为本次请求命中上下文缓存的输入 tokens，是多轮模型调用的累计值，开启方式见[上下文缓存](knowledgechat.md#section-context-cache-title)。 |

**output.choices\[\] 结构**

| 名称 | 类型 | 描述 |
| --- | --- | --- |
| message | object | 一条消息，包含模型回复的内容、工具调用信息和当前所处阶段。 |
| message.role | string | 角色：`user`、`assistant`、`tool`。 |
| message.content | string\\\|array | 生成内容/工具返回内容。`planning` 阶段为规划文本流，`generating` 阶段为回答文本流，边界帧可为空字符串。也可是多模态数组。 |
| message.id | string | 本次 run 的唯一 ID（如 `run--xxxx`），同一轮内不变。 |
| message.type | string | 消息类型：`ai`（assistant 帧，含思考/planning/生成）、`tool`（工具返回帧）。 |
| message.tool\_calls | array<object> | 工具调用信息。仅 `tool_calling` 帧携带，其余为 `[]`。每个元素含 `index` / `id` / `type`(固定 `function`) / `function.name` / `function.arguments`（JSON 字符串，需二次解析）。 |
| message.tool\_call\_id | string | 工具返回帧：对应 `tool_calls[].id`，用于关联触发帧与返回帧。 |
| message.additional\_kwargs | object | 附加参数。assistant 帧为 `{}`；tool 帧携带 `extra_json`，为工具返回的结构化结果（检索类工具为 `docs` 切片数组）。 |
| message.extra | object | 步骤状态信息。见下表。 |
| message.response\_metadata | object | 请求模型调用详细信息。边界帧携带 `agent_name`、`request_id`，有时含 `model_name`、`finish_reason`；普通片段为 `{}`。 |
| finish\_reason | string | 生成结束原因，仅尾包输出 `stop`；流式片段为 `""`。 |

**message.extra 结构**

| 名称 | 类型 | 描述 |
| --- | --- | --- |
| group | string | 大阶段：`planning`（规划阶段，包含开始和结束事件）、`generating`（生成阶段，包含开始和结束事件）。工具调用时大阶段还是 `planning`，只是细分步骤变成 `tool_calling`。 |
| step | string | 当前步骤：`planning`、`tool_calling`、`generating`。`step_change` 有时可能不返回，建议以 `step` 为准。 |
| step\_change | string | 步骤变化事件：`plan_start` / `plan_end` / `tool_calling` / `tool_return` / `generation_start` / `generation_end`，或空（进行中）。空包时可能不存在。 |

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
> 计费比例与有效期以百炼官方文档[上下文缓存](../../../model-user-guide/model-experience/text-generation-model/context-cache.md)、[显式缓存最佳实践](../../../model-user-guide/use-cases/explicit-cache-guide.md)及控制台账单为准。内部实测隐式缓存命中率约为显式缓存的 75%，仅供参考，非官方指标。

<a id="开启显式缓存"></a>

<a id="section-context-cache-enable-explicit"></a>

### 开启显式缓存

在 `parameters.agent_options` 中增加 `enable_cache_control` 即可，默认 `false`，其余参数保持不变：

<a id="code-block-3"></a>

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
| 一次性单轮短问答 | 只创建、不命中，白付 25% 创建溢价 |
| 前缀不足 1024 Token | 达不到最小缓存长度，不会产生缓存 |
| 请求间隔超过 5 分钟的低频调用 | 显式缓存 5 分钟过期，下次请求必然重新创建 |
| 多模态文档场景的跨请求复用 | 图片内容块参与前缀计算，跨请求容易因图片块变化而缓存失效；此类场景建议只指望单请求内的收益 |
| 每次会话都换知识库 / 换问答服务配置 | 前缀（含表结构、知识库信息）不同，无法复用 |

> **说明**
>
> 上述“不建议”仅指显式缓存收益不划算。若服务运行在 qwen3.6-plus 上（不支持隐式缓存），不开启 `enable_cache_control` 并不会退化成隐式缓存兜底，而是完全没有缓存。若这些场景仍希望有一定缓存收益，可评估后照常开启。

<a id="查看缓存命中"></a>

<a id="section-context-cache-observe"></a>

### 查看缓存命中

响应终结帧 `usage` 中的 `cached_tokens` 即本次请求命中缓存的输入 Token 数：

<a id="code-block-4"></a>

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

1.  **两种缓存互斥**：传了 `enable_cache_control: true` 即走显式缓存，不再走隐式缓存。qwen3.6-plus 上不存在隐式缓存，服务运行在该模型上时不开启就是无缓存，而非“退化成隐式”。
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
3.  与不传该参数的同样请求做 A/B 对比，记录两组实际 `cached_tokens`、首包延迟和账单。当前默认模型 qwen3.8-max 支持隐式缓存，不传该参数的基线也可能命中，不应预设为 0。按「适用场景」的判据决定是否常态开启。

<a id="企业版知识库-acl"></a>

<a id="h-ragapi-knowledge-chat-acl"></a>

## 企业版知识库 ACL

企业版知识库（`enterprise-pro`）支持文档级权限过滤。通过请求头 `X-DashScope-Rag-IdentityTags` 传入用户身份标签，值为 JSON 数组字符串，例如 `["u:dtalk:10086","d:dtalk:4521"]`。Agent 在问答过程中每次检索都按同一身份过滤，无权文档不会进入模型上下文。

-   身份标签必须由业务服务端构造并注入，不能由终端拼接。
-   不传身份标签时按公开身份处理，只能命中公开文档。
-   对非企业版知识库传入身份标签会返回 `AclNotEnabled`。

将 `{workspaceId}` 替换为业务空间 ID，`parameters.agent_options.agent_id` 替换为已发布的问答服务 ID。以下示例以钉钉用户 `10086` 和所属部门 `4521` 的身份发起问答，使用 `-N` 逐帧查看 SSE 响应：

<a id="code-block-5"></a>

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

详见[企业版知识库 ACL](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-acl.md)和[ACL 端到端实践](../../../application-user-guide/agent-context/knowledge-base/best-practices/acl-best-practice.md)。

<a id="错误码"></a>

<a id="section-error-codes-title"></a>

## 错误码

先检查 HTTP 状态和响应类型，鉴权等错误可能在 HTTP 层返回。收到 SSE 流后，同时检查 `event: error` 和 `data:` 中的错误 JSON（`code`、`message`、`request_id`）。例如，服务不存在时，HTTP 400 的 `data:` 中可能包含 `AgentApp.NotFound`。详细处理方式见[错误判断](../rag-api-errors.md#parse-error)。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `ParamField.Error` | 字段类型不匹配或超出范围，例如 `temperature` 不在 `[0.0, 2.0]`、`max_completion_tokens <= 0`、`session_file_max_parse_length <= 0`，或向布尔开关、提示词等非空字段传入了 `null`。 |
| 400 | `ParamValue.Error` | 请求参数业务校验失败，例如 `agent_model` 不在支持列表、知识库未绑定到当前问答服务、`kb_search_configs[].id` 重复、单库调优字段值非法，或单个知识库的 `search_filters` 超过 20 个过滤条件。 |
| 401 | InvalidApiKey | 鉴权失败，API Key 无效或缺失。 |
| 500 | AgentApp.NotFound | Agent 不存在或未发布等服务端错误，以 SSE error 帧返回。 |

<a id="示例"></a>

<a id="section-examples-title"></a>

## 示例

以下示例向已发布的知识问答服务提问“什么是百炼知识库？”，`agent_id` 替换为实际问答服务 ID。

<a id="curl"></a>

<a id="section-examples-curl"></a>

### cURL

<a id="code-block-6"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/knowledge/chat" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{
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
    "stream": true
  }'
```

<a id="在线干预模型-推理参数与单库检索调优"></a>

### 在线干预模型、推理参数与单库检索调优

<a id="code-block-7"></a>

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

<a id="python"></a>

<a id="section-examples-python"></a>

### Python

<a id="code-block-8"></a>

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
