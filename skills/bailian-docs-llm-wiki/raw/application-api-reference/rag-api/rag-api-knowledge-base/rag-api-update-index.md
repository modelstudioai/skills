---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-update-index
---

# 更新知识库

修改指定知识库的名称、描述、重排序最低分数等基本信息。

<a id="请求"></a>

<a id="h-ragapi-update-index-endpoint"></a>

## 请求

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/update`

<a id="h-ragapi-update-index-prereq"></a>

用业务空间 ID 配置 [Knowledge API 地址](../rag-api-overview.md#h-ragapi-overview-endpoint)，并使用同一空间的[百炼 API Key 鉴权](../rag-api-authentication.md)。

`DenseSimilarityTopK`、`SparseSimilarityTopK`、`PipelineCommercialType` 等字段为 POP 专有，REST 接口不支持，请勿传入。

> **警告**
>
> 参数名为 `id`，不是 `index_id` 或 `indexId`。请注意与其他接口的命名差异。

[请求体](#h-ragapi-update-index-req) · [请求示例](#h-ragapi-update-index-eg) · [返回字段](#h-ragapi-update-index-dto) · [响应示例](#h-ragapi-update-index-resp) · [错误码](#h-ragapi-update-index-err)

<a id="请求体"></a>

<a id="h-ragapi-update-index-req"></a>

### 请求体

按字段组查找

-   [`wikiConfig`](#kb-in-wikiConfig)
-   [`wikiConfig.extraction`](#kb-in-wikiConfig--extraction)
-   [`data`](#kb-out-data)

点按完整路径选中后即可复制。

<a id="kb-in-id"></a>

`id`string必填

示例值 `your-kb-id`

要更新的知识库 ID。此接口的字段名为 `id`。

<a id="kb-in-name"></a>

`name`string可选

示例值 `your-kb-name`

知识库名称。长度 1–20 字符，支持 Unicode letter 分类字符（含英文、中文、数字等），可含半角冒号(:)、下划线(\_)、半角句号(.)或短划线(-)。

<a id="kb-in-description"></a>

`description`string可选

示例值 `your-kb-description`

知识库描述信息。

<a id="kb-in-rerankMinScore"></a>

`rerankMinScore`number可选

示例值 `0.01`

重排序最低分数阈值，取值范围 \[0, 1\]。分数低于该值的切片会被过滤。

<a id="wiki-配置"></a>

<a id="h-ragapi-update-index-wiki"></a>

### Wiki 配置

通过本接口可开启、关闭 Wiki 或修改 Wiki 配置。开启 Wiki 需要旗舰版（`enterprise`）或企业版（`enterprise-pro`），知识场景为基础文档问答（`basic_document_qa`）。参见[Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)及[计费说明](../../../application-user-guide/agent-billing/billing-for-knowledge-base.md#h-ragbilling-model-wiki)。

> **说明**
>
> 开启 Wiki 时，`wikiConfig` 为必填项，且必须包含 `extraction` 配置组。已开启状态下修改配置时，仅更新本次传入的字段，未传入的字段保持原值，不会重复触发开启，修改立即生效。使用中需注意以下边界情况：**关闭后重新开启**必须重新提供完整的 `wikiConfig.extraction`（关闭后不保留原有配置），否则会返回 `WikiConfigInvalid`；**未开启状态下仅传入 `wikiConfig` 而不传 `wikiEnabled`** 时，接口返回成功但不会开启 Wiki（静默不生效）；**`wikiConfig` 传入空对象 `{}`** 会返回 `BadRequest.EmptyInput`，如需保持 Wiki 配置不变，可省略 `wikiEnabled`、`wikiAutoUpdate` 和 `wikiConfig` 三个请求字段，或将这三个字段均传为 `null`。

<a id="kb-in-wikiEnabled"></a>

`wikiEnabled`boolean可选

示例值 `false`

Wiki 开关。不传或传 `null` 表示不改变开关状态；传 `true` 开启，传 `false` 关闭。开启与关闭均为异步。

<a id="kb-in-wikiAutoUpdate"></a>

`wikiAutoUpdate`boolean条件必填

Wiki 自动更新开关。不传或传 `null` 表示不修改；当前仅支持自动更新模式，只能传 `true`；`wikiEnabled` 为 `true` 时必填。

<a id="kb-in-wikiConfig"></a>

`wikiConfig`object条件必填

开启 Wiki 时必填。更新配置时，只传需要修改的字段。

子字段（1）

<a id="kb-in-wikiConfig--extraction"></a>

`extraction`object条件必填

wikiConfig.extraction

开启 Wiki 时必填。更新配置时，只传需要修改的字段。

子字段（4）

<a id="kb-in-wikiConfig--extraction--synthesisModelId"></a>

`synthesisModelId`string条件必填

wikiConfig.extraction.synthesisModelId

Wiki 抽取模型。  
开启时必传，可选 `qwen3.8-flash`、`qwen3.8-max`、`qwen3.7-plus`；  
已开启状态下修改时缺省即不修改，带来时不可为空白。

<a id="kb-in-wikiConfig--extraction--extractionGranularity"></a>

`extractionGranularity`string条件必填

wikiConfig.extraction.extractionGranularity

提取粒度。开启时必传，无默认值，可选 `focused`、`standard`、`exhaustive`；已开启状态下修改时缺省即不修改。

<a id="kb-in-wikiConfig--extraction--contentInstructions"></a>

`contentInstructions`string可选

wikiConfig.extraction.contentInstructions

Wiki 内容生成要求。空串表示清空该项，不传表示不修改；不超过 4000 字符。

<a id="kb-in-wikiConfig--extraction--extractionInstructions"></a>

`extractionInstructions`string可选

wikiConfig.extraction.extractionInstructions

Wiki 提取重点。空串表示清空该项，不传表示不修改；不超过 4000 字符。

<a id="请求示例"></a>

<a id="h-ragapi-update-index-eg"></a>

### 请求示例

设置同一业务空间的 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `YOUR_` 开头的值换成实际 ID。

<a id="sec-tabs"></a>

<a id="基本信息"></a>

<a id="基本信息-h4"></a>

#### 基本信息

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/update" \
    --data '{
      "id": "YOUR_INDEX_ID",
      "name": "your-kb-name",
      "description": "your-kb-description",
      "rerankMinScore": 0.01
    }'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "id": "YOUR_INDEX_ID",
  "name": "your-kb-name",
  "description": "your-kb-description",
  "rerankMinScore": 0.01
}
```

<a id="修改-wiki"></a>

<a id="修改-wiki-h4"></a>

#### 修改 Wiki

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/update" \
    --data '{
      "id": "YOUR_INDEX_ID",
      "wikiConfig": {
        "extraction": {
          "synthesisModelId": "qwen3.8-max",
          "extractionGranularity": "standard",
          "contentInstructions": "使用简洁中文，优先展示核心组件和处理流程。"
        }
      }
    }'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "id": "YOUR_INDEX_ID",
  "wikiConfig": {
    "extraction": {
      "synthesisModelId": "qwen3.8-max",
      "extractionGranularity": "standard",
      "contentInstructions": "使用简洁中文，优先展示核心组件和处理流程。"
    }
  }
}
```

<a id="关闭-wiki"></a>

<a id="关闭-wiki-h4"></a>

#### 关闭 Wiki

**关闭会删除页面、人工编辑内容和历史版本，无法恢复。**

重新开启 Wiki 时需要再次提供完整的 `wikiConfig.extraction` 配置。

<a id="fig-code-group-3"></a>

<a id="fig-code-group-3-请求命令-tab"></a>

请求命令

<a id="code-code-group-3-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS --max-time 45 -H @- -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/update" \
    --data '{
      "id": "YOUR_INDEX_ID",
      "wikiEnabled": false
    }'
```

<a id="fig-code-group-3-请求体-tab"></a>

请求体

<a id="code-code-group-3-请求体"></a>

```json
{
  "id": "YOUR_INDEX_ID",
  "wikiEnabled": false
}
```

<a id="返回字段"></a>

<a id="h-ragapi-update-index-dto"></a>

## 返回字段

开关变更异步生效。请求成功后再检查 Wiki 状态。

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`。

<a id="kb-out-status_code"></a>

`status_code`integer

响应体中的状态码。排查失败请求时，同时检查 HTTP 状态码和 `code`。

<a id="kb-out-request_id"></a>

`request_id`string

请求唯一标识，排查问题时请提供此 ID。

<a id="kb-out-success"></a>

`success`boolean

请求是否成功。知识库不存在或参数无效时，响应可能省略 `success` 和 `status`。请检查 HTTP 状态码和 `code`。

<a id="kb-out-message"></a>

`message`string

提示信息，成功时为 `success`。

<a id="kb-out-status"></a>

`status`string

请求成功时为 `SUCCESS`。失败时可能为 `FAILED` 或 `ERROR`，请结合 `code` 和 `message` 排查。

<a id="kb-out-data"></a>

`data`object

仅返回知识库 ID 与创建、更新时间，不含 Wiki 开关状态或配置。

子字段（3）

<a id="kb-out-data--id"></a>

`id`string

data.id

知识库 ID。

<a id="kb-out-data--updated_at"></a>

`updated_at`integer

data.updated\_at

更新时间，毫秒级 Unix 时间戳。

<a id="kb-out-data--created_at"></a>

`created_at`integer

data.created\_at

创建时间，毫秒级 Unix 时间戳。

<a id="响应示例"></a>

<a id="h-ragapi-update-index-resp"></a>

### 响应示例

更新成功返回 200。

<a id="code-block"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {
    "updated_at": 1782191157000,
    "created_at": 1782180218000,
    "id": "your-kb-id"
  },
  "success": true,
  "message": "success",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "SUCCESS"
}
```

<a id="错误码"></a>

<a id="h-ragapi-update-index-err"></a>

## 错误码

下表列出知识库更新和 Wiki 配置错误。其他错误见 [Knowledge API 错误码](../rag-api-errors.md)。

| HTTP 状态码 | 错误码（`code`） | 说明 |
| --- | --- | --- |
| 400 | `Index.WikiEditionNotSupported` | 开启 Wiki 需要旗舰版或企业版。降配至标准版时不能同时开启 Wiki。 |
| 400 | `Index.WikiSceneNotSupported` | 开启时知识场景不是 `basic_document_qa` |
| 400 | `WikiConfigInvalid` | Wiki 配置键非法，按 `message` 里的字段名定位 |
| 409 | `Index.WikiOperationConflict` | 开启中要求关闭、关闭中要求开启，或降配时 Wiki 正在开启中 |
| 400 | `Index.IndexNotExist` | 核对 `id` 是否为当前业务空间中已有的知识库 ID。 |
| 400 | `Index.InvalidParameter` | 检查参数范围。例如，`rerankMinScore` 取值为 0–1。开启 Wiki 时检查是否传入 `wikiAutoUpdate` 并设为 `true`。 |
| 400 | `BadRequest.EmptyInput` | `wikiConfig` 传了空对象 `{}` |
| 401 | `InvalidApiKey` | API Key 缺失或无效。 |

> **警告**
>
> 关闭 Wiki 会删除该知识库已生成的全部 Wiki Page 与本体知识图谱（含人工编辑内容和版本历史），无法恢复；再次开启需重新提供完整配置、对全部文档重新生成并再次计费，Page 使用新的 Page ID 并从 V1 开始。已创建的 Wiki 检索服务实例及其 `agent_id` 保留，重新开启完成后原 `agent_id` 自动恢复可用。详见[关闭 Wiki](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md#h-ragwiki-disable)。
