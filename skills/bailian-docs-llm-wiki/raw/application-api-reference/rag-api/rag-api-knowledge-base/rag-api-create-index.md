---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-create-index
---

# 创建知识库并导入

一次请求创建知识库并导入文件，合并 CreateIndex 与 SubmitIndexJob 两步操作。可同时开启 Wiki 生成。

<a id="接口"></a>

<a id="h-ragapi-create-index-endpoint"></a>

## 接口

POST`https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/create_v2`

<a id="前提"></a>

<a id="h-ragapi-create-index-prereq"></a>

### 前提

已获取 API Key 和业务空间 ID，并完成鉴权配置，详见[API 总览](../rag-api-overview.md)与[鉴权说明](../rag-api-authentication.md)。

按文件导入前先[确认解析成功](../rag-api-data-import/rag-api-describe-file.md)。保存返回的知识库和任务 ID，再[检查导入任务和逐文档结果](../rag-api-sync-jobs/rag-api-get-sync-job-status.md)。

[请求体](#h-ragapi-create-index-req) · [文件和类目示例](#h-ragapi-create-index-eg) · [ADB-PG](#adb-pg) · [Wiki](#h-ragapi-create-index-wiki) · [类型与场景](#h-ragapi-create-index-scene) · [响应](#h-ragapi-create-index-resp) · [错误码](#h-ragapi-create-index-err)

<a id="请求体"></a>

<a id="h-ragapi-create-index-req"></a>

## 请求体

按参数组查找

选择参数组，展开子字段。点按字段下方的完整路径可选中路径，再使用复制命令。

**请求体**

-   [`dataSources`](#kb-in-dataSources)
-   [`metaExtractColumns`](#kb-in-metaExtractColumns)
-   [`columns`](#kb-in-columns)
-   [`wikiConfig`](#kb-in-wikiConfig)
-   [`wikiConfig.extraction`](#kb-in-wikiConfig--extraction)

**响应**

-   [`data`](#kb-out-data)

> **警告**
>
> 按文件导入时，请在请求体中传入 `docIds`。如果错误信息提示缺少 `doc_ids`，请检查 `docIds` 的拼写及数组是否为空。

<a id="基本参数"></a>

<a id="h-ragapi-create-index-basic"></a>

### 基本参数

<a id="kb-in-name"></a>

`name`string必填

知识库名称，1-20 字符，业务空间内唯一

示例：`your-kb-name`

<a id="kb-in-description"></a>

`description`string可选

知识库描述，0-500 字符，默认为空

示例：`your-kb-description`

<a id="kb-in-structureType"></a>

`structureType`string必填

结构类型。`document` 和 `multimedia` 使用 `unstructured`，`table` 使用 `structured`。  
图片问答（`knowledgeType=image`、`knowledgeScene=image_qa`）按 `sourceType` 选择：从文件数据集导入图片文件（`DATA_CENTER_FILE` 或 `DATA_CENTER_CATEGORY`）时传 `unstructured`；从表格数据集导入结构化数据表（`DATA_CENTER_STRUCTURED_TABLE`）时传 `structured`，并提供 `tableIds` 和 `columns`。

示例：`unstructured`

<a id="kb-in-knowledgeType"></a>

`knowledgeType`string可选

知识库类型取值：  
1\. `document`（文档搜索）  
2\. `table`（数据查询）  
3\. `image`（图片问答，结构类型取决于导入的数据源）  
4\. `multimedia`（音视频搜索）  
必须与 `knowledgeScene` 同时提供或同时省略；  
同时省略时，系统按 `structureType` 采用默认配置。  
场景约束见下表

示例：`image`

<a id="kb-in-knowledgeScene"></a>

`knowledgeScene`string可选

使用场景，取值取决于 `knowledgeType`，必须与 `knowledgeType` 同时提供或同时省略。  
注意：`lite_document_qa` 要求 `sinkType=BUILT_IN`；  
`visual_perception_qa` 和 `image_qa` 要求通过 `multimodalEmbeddingModelName` 指定多模态向量模型。  
此外 `document` 还接受 `visual_document_qa`（图文并茂回复），但控制台已不再提供该入口

示例：`image_qa`

<a id="kb-in-sinkType"></a>

`sinkType`string必填

向量存储类型。  
`DEFAULT`、`BUILT_IN` 均表示平台内置向量存储；  
`ADB` 表示 AnalyticDB for PostgreSQL，需同时传 `sinkInstanceId` 和 `sinkRegion`。  
`lite_document_qa` 仅支持 `BUILT_IN`

示例：`DEFAULT`

<a id="kb-in-sourceType"></a>

`sourceType`string必填

导入模式。  
`DATA_CENTER_FILE`：按指定文件导入，必须传 `docIds`；  
`DATA_CENTER_CATEGORY`：按类目导入，必须传 `categoryIds`；  
`DATA_CENTER_STRUCTURED_TABLE`：按结构化数据表导入，适用于数据查询及从表格数据集导入数据的图片问答，必须传 `tableIds` 和 `columns`。  
顶层 `sourceType` 决定参数校验分支，`dataSources` 中的同名字段不能替代它

示例：`DATA_CENTER_FILE`

<a id="kb-in-embeddingModelName"></a>

`embeddingModelName`string可选

向量嵌入模型名称，如 `text-embedding-v3`、`text-embedding-v4`、`qwen3.7-text-embedding`。  
基础文档问答未传时默认为 `text-embedding-v3`

示例：`text-embedding-v4`

<a id="kb-in-multimodalEmbeddingModelName"></a>

`multimodalEmbeddingModelName`string条件必填

多模态向量模型名称，如 `qwen3-vl-embedding`。  
`knowledgeScene` 为 `visual_perception_qa` 或 `image_qa` 时必填，缺失或取值非法会返回 `invalid multi embedding model`；  
音视频搜索场景可选传

示例：`qwen3-vl-embedding`

<a id="kb-in-docIds"></a>

`docIds`array条件必填

`sourceType=DATA_CENTER_FILE` 时必填。将 [addFile](../rag-api-data-import/rag-api-add-file.md) 返回的 `fileId` 或通过 [listFile](../rag-api-data-import/rag-api-list-file.md) 查到的文件 ID 放入 `docIds` 数组，建议一次导入不超过 10000 个文件。仅传 `categoryIds` 或误用 `fileIds`、`file_ids`、`documentIds` 会导致参数校验失败。

示例：`["your-file-id-1","your-file-id-2"]`

<a id="kb-in-categoryIds"></a>

`categoryIds`array条件必填

`sourceType=DATA_CENTER_CATEGORY` 时必填的类目 ID 列表；  
仅传 `docIds` 不能替代。  
通过指定类目 ID，可导入对应类目下的所有文件，建议导入不超过 10000 个。  
类目 ID 通过 [listCategory](../rag-api-data-import/rag-api-list-category.md) 获取

示例：`["your-category-id"]`

尚无类目时，可先[新增类目](../rag-api-data-import/rag-api-add-category.md)，再[上传并注册文件](../rag-api-data-import.md)。已有知识库时，直接[按类目追加文档](../rag-api-sync-jobs/rag-api-submit-sync-job.md#h-ragapi-submit-sync-job-eg)。

<a id="kb-in-dataSources"></a>

`dataSources`array<object>可选

数据源配置列表，可不传。  
子字段 `sourceType` 不能替代顶层 `sourceType` 决定导入模式；  
如填写，建议与顶层 `sourceType` 保持一致。

示例：`[{"sourceType":"DATA_CENTER_FILE"}]`

子字段（1）

<a id="kb-in-dataSources-array--sourceType"></a>

`sourceType`string可选

dataSources\[\].sourceType

数据源类型

<a id="kb-in-pipelineCommercialType"></a>

`pipelineCommercialType`string可选

规格类型取值：  
1\. `standard`（标准版，默认）  
2\. `enterprise`（旗舰版）  
3\. `enterprise-pro`（企业版，支持文档级 [ACL](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-acl.md)）

示例：`enterprise`

<a id="kb-in-pipelineCommercialCu"></a>

`pipelineCommercialCu`integer条件必填

RCU 数量，取值范围 1-200。  
`pipelineCommercialType` 为 `enterprise` 或 `enterprise-pro` 时必填，否则返回 `Required parameter(index_commercial_cu) missing or invalid`

示例：`1`

<a id="kb-in-pipelineRetrieveRateLimitStrategy"></a>

`pipelineRetrieveRateLimitStrategy`string可选

知识库依赖链路限流处理策略，仅旗舰版和企业版使用。当前支持 `downgrade`（降级为轻量级链路检索），默认为 `downgrade`

<a id="切片与解析参数"></a>

<a id="h-ragapi-create-index-chunking"></a>

### 切片与解析参数

<a id="kb-in-chunkMode"></a>

`chunkMode`string可选

切片模式，默认为 `auto`（智能切分）。可选 `length`（按长度）、`page`（按页）、`regex`（按正则）及 `h1`~`h5`（按对应层级标题）

<a id="kb-in-chunkSize"></a>

`chunkSize`integer可选

切片大小（字符数），基础文档问答默认为 500，取值范围 1-6000。  
建议值 300-800。  
小于 100 时必须同时设置小于该值的 `overlapSize`

示例：`600`

<a id="kb-in-overlapSize"></a>

`overlapSize`integer可选

相邻切片重叠长度（字符数），默认为 100，取值范围 0-1024，且必须小于 `chunkSize`。  
控制台报文中的 `chunkOverlap` 与该字段等价，二者均可使用

<a id="kb-in-separator"></a>

`separator`string条件必填

分句标识符，仅 `chunkMode=regex` 时生效且必填，如 `(?<=。)`；其他模式下无需传入

<a id="kb-in-enableHeaders"></a>

`enableHeaders`boolean可选

是否将 xlsx、xls 文件首行作为表头并拼接到每个数据切片中，默认为 `false`。仅建议表格含表头时开启

<a id="kb-in-metaExtractColumns"></a>

`metaExtractColumns`array<object>可选

元数据抽取配置，最多 5 个字段。仅在创建知识库时生效，创建后不能通过更新知识库补配。数组元素字段见 [Metadata 抽取配置](#h-ragapi-create-index-metadata)

子字段（6）

<a id="kb-in-metaExtractColumns-array--key"></a>

`key`string必填

metaExtractColumns\[\].key

元数据字段名，长度为 1-50 个字符，仅支持英文和下划线

<a id="kb-in-metaExtractColumns-array--desc"></a>

`desc`string必填

metaExtractColumns\[\].desc

字段描述，长度为 1–1000 个字符。所有提取方式（包括 `constant`）都必须填写，不能传空字符串或只包含空白字符的字符串。支持中文、英文、数字、下划线、短划线、半角句号和半角冒号。

<a id="kb-in-metaExtractColumns-array--type"></a>

`type`string必填

metaExtractColumns\[\].type

提取方式：  
1\. `constant`（常量）  
2\. `variable`（变量）  
3\. `custom_prompt`（大模型）  
4\. `regular`（正则）  
5\. `keywords`（关键词搜索）

<a id="kb-in-metaExtractColumns-array--value"></a>

`value`string必填

metaExtractColumns\[\].value

与 `type` 对应的取值规则，具体要求见下表

<a id="kb-in-metaExtractColumns-array--enableSearch"></a>

`enableSearch`boolean可选

metaExtractColumns\[\].enableSearch

是否让元数据字段和值随文本切片参与知识库检索，默认为 `false`

<a id="kb-in-metaExtractColumns-array--enableLlm"></a>

`enableLlm`boolean可选

metaExtractColumns\[\].enableLlm

是否将元数据字段和值作为大模型回答的输入，默认为 `false`

<a id="检索与重排参数"></a>

<a id="h-ragapi-create-index-retrieval"></a>

### 检索与重排参数

<a id="kb-in-enableRewrite"></a>

`enableRewrite`boolean可选

是否开启多轮对话改写，基础文档问答默认为 `true`

<a id="kb-in-rerankModelName"></a>

`rerankModelName`string可选

排序模型。  
基础文档问答默认为 `qwen3-rerank`。  
也支持 `qwen3-rerank-hybrid`、`gte-rerank`、`gte-rerank-hybrid`；  
后两者后续停止更新，不建议使用

<a id="kb-in-rerankMinScore"></a>

`rerankMinScore`number可选

相似度阈值，基础文档问答默认为 0.01，取值范围 0.01-1.00

<a id="kb-in-rerankTopN"></a>

`rerankTopN`integer可选

重排序后的默认返回条数，默认为 5，取值范围 1-20。  
创建时设置会作为后续 Retrieve 的默认值，Retrieve 请求中的 `rerank_top_n` 可覆盖它

<a id="kb-in-sparseSimilarityTopK"></a>

`sparseSimilarityTopK`integer可选

关键词检索 TopK，默认为 100，取值范围 0-100。与 `denseSimilarityTopK` 之和不超过 200

<a id="kb-in-denseSimilarityTopK"></a>

`denseSimilarityTopK`integer可选

向量检索 TopK，默认为 100，取值范围 0-100。  
与 `sparseSimilarityTopK` 之和不超过 200；  
基础文档问答中，两者之和还必须不小于 `rerankTopN`，确保候选数量覆盖返回条数

<a id="kb-in-rerankMode"></a>

`rerankMode`string可选

排序模型的指令干预模式取值：  
1\. `qa`（问答，默认）  
2\. `similar`（相似匹配）  
3\. `custom`（自定义）

<a id="kb-in-rerankInstruct"></a>

`rerankInstruct`string可选

自定义排序指令，仅 `rerankMode=custom` 时生效

<a id="请求示例"></a>

<a id="h-ragapi-create-index-eg"></a>

### 请求示例

运行 cURL 命令前，设置环境变量 `WORKSPACE_ID` 和 `DASHSCOPE_API_KEY`。将 `your-kb-name` 换成空间内未使用的名称。

<a id="sec-tabs"></a>

<a id="按文件导入"></a>

<a id="按文件导入-h4"></a>

#### 按文件导入

<a id="fig-code-group"></a>

<a id="fig-code-group-请求命令-tab"></a>

请求命令

<a id="code-code-group-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS -H @- \
    -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/create_v2" \
    --data '{
  "name": "your-kb-name",
  "description": "your-kb-description",
  "structureType": "unstructured",
  "sinkType": "DEFAULT",
  "sourceType": "DATA_CENTER_FILE",
  "embeddingModelName": "text-embedding-v4",
  "chunkSize": 600,
  "docIds": [
    "your-file-id-1",
    "your-file-id-2"
  ],
  "dataSources": [
    {
      "sourceType": "DATA_CENTER_FILE"
    }
  ]
}'
```

<a id="fig-code-group-请求体-tab"></a>

请求体

<a id="code-code-group-请求体"></a>

```json
{
  "name": "your-kb-name",
  "description": "your-kb-description",
  "structureType": "unstructured",
  "sinkType": "DEFAULT",
  "sourceType": "DATA_CENTER_FILE",
  "embeddingModelName": "text-embedding-v4",
  "chunkSize": 600,
  "docIds": [
    "your-file-id-1",
    "your-file-id-2"
  ],
  "dataSources": [
    {
      "sourceType": "DATA_CENTER_FILE"
    }
  ]
}
```

<a id="fig-code-group-响应示例-tab"></a>

响应示例

<a id="code-code-group-响应示例"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "success": true,
  "message": "success",
  "data": {
    "pipelineId": "h6a85zj8oc",
    "ingestionId": "7f90991a5ec24ad28c8d309ac37e6dd3",
    "status": "PENDING",
    "created_at": 1783657930436,
    "updated_at": 1783657930436
  },
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "SUCCESS"
}
```

将 [`docIds`](#kb-in-docIds) 替换为已解析的文件 ID 列表。

[响应字段](#h-ragapi-create-index-dto) · [检查导入结果](../rag-api-sync-jobs/rag-api-get-sync-job-status.md)

<a id="按类目导入"></a>

<a id="按类目导入-h4"></a>

#### 按类目导入

<a id="fig-code-group-2"></a>

<a id="fig-code-group-2-请求命令-tab"></a>

请求命令

<a id="code-code-group-2-请求命令"></a>

```bash
printf 'Authorization: Bearer %s\n' "$DASHSCOPE_API_KEY" |
  curl -q -sS -H @- \
    -H "Content-Type: application/json" \
    "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/create_v2" \
    --data '{
  "name": "your-kb-name",
  "description": "your-kb-description",
  "structureType": "unstructured",
  "sinkType": "DEFAULT",
  "sourceType": "DATA_CENTER_CATEGORY",
  "embeddingModelName": "text-embedding-v4",
  "chunkSize": 600,
  "categoryIds": [
    "your-category-id"
  ]
}'
```

<a id="fig-code-group-2-请求体-tab"></a>

请求体

<a id="code-code-group-2-请求体"></a>

```json
{
  "name": "your-kb-name",
  "description": "your-kb-description",
  "structureType": "unstructured",
  "sinkType": "DEFAULT",
  "sourceType": "DATA_CENTER_CATEGORY",
  "embeddingModelName": "text-embedding-v4",
  "chunkSize": 600,
  "categoryIds": [
    "your-category-id"
  ]
}
```

<a id="fig-code-group-2-响应示例-tab"></a>

响应示例

<a id="code-code-group-2-响应示例"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "success": true,
  "message": "success",
  "data": {
    "pipelineId": "h6a85zj8oc",
    "ingestionId": "7f90991a5ec24ad28c8d309ac37e6dd3",
    "status": "PENDING",
    "created_at": 1783657930436,
    "updated_at": 1783657930436
  },
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "SUCCESS"
}
```

按类目导入时，顶层 `sourceType` 必须改为 `DATA_CENTER_CATEGORY`，并传入 `categoryIds`。无需传 `docIds`，也可不传 `dataSources`。

将 [`categoryIds`](#kb-in-categoryIds) 替换为实际类目 ID 列表。

[响应字段](#h-ragapi-create-index-dto) · [检查导入结果](../rag-api-sync-jobs/rag-api-get-sync-job-status.md)

`PENDING` 表示导入任务正在等待执行。保存 `data.pipelineId` 和 `data.ingestionId`，用于查询进度。

旗舰版和企业版的规格参数

创建旗舰版（`enterprise`）或企业版（`enterprise-pro`）时，还需在请求体同级传入以下字段；不传 `pipelineCommercialType` 时默认为 `standard`：

<a id="code-block"></a>

```json
{
  "pipelineCommercialType": "enterprise",
  "pipelineCommercialCu": 1
}
```
已有 BASE\_URL 和 BAILIAN\_API\_KEY 时如何调用

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`{workspace_id}` 为业务空间 ID），`BAILIAN_API_KEY` 为阿里云百炼 API Key。

如果已设置这两个变量，可将命令中的 `https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com` 换成 `$BASE_URL`，将 `$DASHSCOPE_API_KEY` 换成 `$BAILIAN_API_KEY`。

<a id="结构化数据与外部存储参数"></a>

<a id="h-ragapi-create-index-structured"></a>

### 结构化数据与外部存储参数

<a id="kb-in-tableIds"></a>

`tableIds`array条件必填

`sourceType=DATA_CENTER_STRUCTURED_TABLE` 时必填的数据表 ID 列表；包含多个 ID 时仅取第一个。ID 在数据连接的表格列表中获取

<a id="kb-in-columns"></a>

`columns`array<object>条件必填

`sourceType` 为 `DATA_CENTER_STRUCTURED_TABLE` 时必填。每个对象配置一列。

子字段（4）

<a id="kb-in-columns-array--name"></a>

`name`string可选

columns\[\].name

表中的列名。

<a id="kb-in-columns-array--type"></a>

`type`string可选

columns\[\].type

列类型。可选 `string`、`double`、`long`、`datetime` 或 `image_url`。表格中的图片地址列使用 `image_url`，图片问答知识库的 `knowledgeType` 使用 `image`。

<a id="kb-in-columns-array--isSearch"></a>

`isSearch`boolean可选

columns\[\].isSearch

是否在此列中检索。默认为 `true`。

<a id="kb-in-columns-array--isRecall"></a>

`isRecall`boolean可选

columns\[\].isRecall

是否将此列用于生成回答。默认为 `true`。

<a id="kb-in-connectId"></a>

`connectId`string可选

自定义数据库连接器 ID，替代旧字段 `datasourceCode`，与 `table` 配合使用。  
通过数据中心已有 `tableIds` 导入时无需传入，且不能用 `connectId + table` 替代本接口要求的 `tableIds`

<a id="kb-in-datasourceCode"></a>

`datasourceCode`string可选

旧版数据源 Code，建议改用 `connectId`。仅使用自定义数据库来源时需要，与 `database`、`table` 配合使用

<a id="kb-in-database"></a>

`database`string可选

自定义数据库名称，仅使用自定义数据库来源时需要，与 `datasourceCode` 或 `connectId`、`table` 配合使用

<a id="kb-in-table"></a>

`table`string可选

自定义数据表名称，仅使用自定义数据库来源时需要，与 `datasourceCode` 或 `connectId`、`database` 配合使用

<a id="kb-in-sinkInstanceId"></a>

`sinkInstanceId`string条件必填

AnalyticDB for PostgreSQL 实例 ID，`sinkType=ADB` 时必填，否则返回 `Required parameter(db_instance_id) missing or invalid`

<a id="kb-in-sinkRegion"></a>

`sinkRegion`string条件必填

AnalyticDB for PostgreSQL 实例地域，`sinkType=ADB` 时必填

<a id="adb-pg"></a>

用 ADB-PG 存储向量

示例从数据中心导入两份文件，将向量写入北京地域的 AnalyticDB for PostgreSQL（ADB-PG）实例。请先开启实例的向量检索引擎优化，确认百炼可通过[服务关联角色](../../more/bailian-service-linked-role.md#7deade0402e0y)访问实例。将 `YOUR_ADB_INSTANCE_ID` 和两个文件 ID 换成实际值。

<a id="code-block-2"></a>

```bash
curl -X POST "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/create_v2" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "adb-docs",
    "structureType": "unstructured",
    "sinkType": "ADB",
    "sinkInstanceId": "YOUR_ADB_INSTANCE_ID",
    "sinkRegion": "cn-beijing",
    "sourceType": "DATA_CENTER_FILE",
    "docIds": ["YOUR_FILE_ID_A", "YOUR_FILE_ID_B"],
    "knowledgeType": "document",
    "knowledgeScene": "basic_document_qa",
    "embeddingModelName": "text-embedding-v3",
    "chunkSize": 600
  }'
```

1.  用返回的 `data.pipelineId` 和 `data.ingestionId` 分别作为 `index_id` 和 `job_id`，[查询导入任务](../rag-api-sync-jobs/rag-api-get-sync-job-status.md)。等待 `data.ingestion_status` 变为 `COMPLETED`，再按 `doc_id` 检查两份文件的 `status` 是否均为 `FINISH`。
2.  [核对存储实例](rag-api-list-indices.md#h-ragapi-list-indices-rows)，确认知识库绑定了指定的 ADB-PG 实例。
3.  用建库返回的 `data.pipelineId` 作为 `index_id` 调用[单库检索](../knowledge/rag-api-retrieve.md)。在返回的 `data.nodes` 中，核对 `metadata.pipeline_id` 和 `metadata.doc_id` 是否对应目标知识库和文件，再检查 `text` 是否包含文件中的原文。如需通过[知识检索](../knowledge/knowledgesearch.md)调用，先发布绑定该库的检索服务，再用服务的 `agent_id` 查询。

> **说明**
>
> -   通过数据中心已有数据表创建数据查询知识库时，最小参数组合为 `sourceType=DATA_CENTER_STRUCTURED_TABLE`、`tableIds` 和 `columns`。`connectId`、`datasourceCode`、`database`、`table` 仅用于自定义数据库来源，不是该路径的必填项。
> -   `createIndexType`、`channelType` 暂不开放，请勿传入。
> -   控制台浏览器中的网络请求使用控制台内部网关和专用参数，与公开 API 的鉴权、端点和参数契约不同。请以本页为准，不要直接照抄控制台报文调用公开 API。
> -   本接口不支持通过 `dataSync` 开启控制台的“自动同步知识索引”，额外传入 `dataSync:true` 不生效。类目新增文件后，需调用[提交导入任务](../rag-api-sync-jobs/rag-api-submit-sync-job.md)按类目追加导入；在数据集中同名重新上传可能生成新的文件 ID，不会自动替换知识库中的旧文档；该操作也不会删除知识库中已从数据集移除的文档，删除文件需在数据集和知识库中分别进行。
> -   控制台报文中的 `dataType` 对应 `structureType`，`cornerstoneParam` 为控制台内部字段，均不属于本接口的独立公开参数。

<a id="wiki-配置参数"></a>

<a id="h-ragapi-create-index-wiki"></a>

### Wiki 配置参数

旗舰版（`pipelineCommercialType=enterprise`）或企业版（`pipelineCommercialType=enterprise-pro`）知识库且知识场景为基础文档问答（`knowledgeScene=basic_document_qa`）时，可在创建知识库的同时开启 Wiki 与本体知识图谱。功能与计费说明见[Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

两种规格都必须指定 [`pipelineCommercialCu`](#kb-in-pipelineCommercialCu)。企业版已全面开放，无需申请白名单。标准版（`standard`）不支持 Wiki。各版本的能力与价格见[知识库规格费用](../../../application-user-guide/agent-billing/billing-for-knowledge-base.md#c8e0de82bfjdy)。

<a id="kb-in-wikiEnabled"></a>

`wikiEnabled`boolean | null可选

是否在创建知识库的同时开启 Wiki。不传或传 `null` 按不开启处理；开启须设为 `true`

示例：`true`

<a id="kb-in-wikiAutoUpdate"></a>

`wikiAutoUpdate`boolean条件必填

Wiki 自动更新开关。  
`wikiEnabled` 为 `true` 时必填；  
当前仅支持自动更新模式，只能传 `true`。  
开启后存量文档自动提交生成，新导入文档完成后自动提交

示例：`true`

<a id="kb-in-wikiConfig"></a>

`wikiConfig`object条件必填

Wiki 生成配置。`wikiEnabled` 为 `true` 时必填。

子字段（1）

<a id="kb-in-wikiConfig--extraction"></a>

`extraction`object条件必填

wikiConfig.extraction

Wiki 抽取配置。启用 Wiki 时必须提供此对象，并同时指定合成模型 `synthesisModelId` 和抽取粒度 `extractionGranularity`。

子字段（4）

<a id="kb-in-wikiConfig--extraction--synthesisModelId"></a>

`synthesisModelId`string条件必填

wikiConfig.extraction.synthesisModelId

Wiki 抽取模型。开启 Wiki 时必填，不能为空，区分大小写。可选值为 `qwen3.8-flash`、`qwen3.8-max`、`qwen3.7-plus`。

<a id="kb-in-wikiConfig--extraction--extractionGranularity"></a>

`extractionGranularity`string条件必填

wikiConfig.extraction.extractionGranularity

提取粒度。开启 Wiki 时必传，无默认值，可选 `focused`（聚焦）、`standard`（标准）、`exhaustive`（详尽）

<a id="kb-in-wikiConfig--extraction--contentInstructions"></a>

`contentInstructions`string可选

wikiConfig.extraction.contentInstructions

Wiki 内容生成要求，控制摘要、页面和首页的表达重点。长度按 Unicode 字符计，不超过 4000 字符

<a id="kb-in-wikiConfig--extraction--extractionInstructions"></a>

`extractionInstructions`string可选

wikiConfig.extraction.extractionInstructions

Wiki 提取重点，指定优先识别的领域实体和概念。长度按 Unicode 字符计，不超过 4000 字符

> **说明**
>
> `wikiEnabled` 为 `true` 时，`wikiConfig` 必填且必须提供 `extraction` 组。Wiki 配置校验不通过时创建请求直接失败，知识库不会创建；校验通过后知识库先创建成功，Wiki 开启随后异步完成，返回成功只代表开启请求已受理。配置校验失败时，`message` 中的字段名为 snake\_case。开启与生成均为异步：开启暂无状态查询接口，建议通过[查询 Agent 列表](../rag-api-agents/rag-api-agent-list.md)（`search_type=wiki`）确认服务已发布后再试检索；生成进度可用[查询生成进度](../rag-api-wiki-generation/rag-api-wiki-progress.md)查看。
>
> 生成进度中的 `data.ready` 是已成功生成 Wiki 的文档数。要验证某份文件是否可检索，请[核对 Wiki 页面和来源文件](../knowledge/knowledgesearch.md#section-wiki-retrieval)。

开启 Wiki

创建旗舰版文档问答知识库并同时开启 Wiki（`wikiEnabled=true`，配置见[Wiki 配置参数](#h-ragapi-create-index-wiki)）：

<a id="code-block-3"></a>

```bash
curl -X POST "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/create_v2" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "wiki-kb",
    "description": "产品帮助文档库",
    "structureType": "unstructured",
    "knowledgeType": "document",
    "knowledgeScene": "basic_document_qa",
    "sinkType": "DEFAULT",
    "sourceType": "DATA_CENTER_FILE",
    "docIds": ["your-file-id"],
    "dataSources": [{"sourceType": "DATA_CENTER_FILE"}],
    "pipelineCommercialType": "enterprise",
    "pipelineCommercialCu": 1,
    "wikiEnabled": true,
    "wikiAutoUpdate": true,
    "wikiConfig": {
      "extraction": {
        "synthesisModelId": "qwen3.8-flash",
        "extractionGranularity": "standard"
      }
    }
  }'
```

<a id="知识库类型与使用场景"></a>

<a id="h-ragapi-create-index-scene"></a>

## 知识库类型与使用场景

`knowledgeType` 和 `knowledgeScene` 对应控制台创建知识库第 1 步的知识库类型和使用场景。两者必须**同时提供或同时省略**，只传一个会报 `knowledgeType and knowledgeScene cannot be empty`；同时省略时，系统按 `structureType` 采用默认配置。

控制台仅在文档搜索类型下提供使用场景选项，其余三种类型的场景由控制台自动填入。API 创建时可同时省略这两个字段，由系统按 `structureType` 采用默认配置；仅在需要指定非默认类型或场景时，才必须成对传入。

| knowledgeType | 控制台名称 | structureType | 可用的 knowledgeScene |
| --- | --- | --- | --- |
| `document` | 文档搜索 | `unstructured` | `basic_document_qa`（基础文档问答）<br>`visual_perception_qa`（视觉理解，富文本文档）<br>`lite_document_qa`（极速问答） |
| `table` | 数据查询 | `structured` | `basic_table_qa`（固定） |
| `image` | 图片问答 | `unstructured`（导入图片文件）或 `structured`（导入结构化数据表） | `image_qa`（固定） |
| `multimedia` | 音视频搜索 | `unstructured` | `basic_multimedia_qa`（固定） |

> **说明**
>
> -   `knowledgeType` 与 `structureType` 不匹配时会报 `knowledgeType and structureType do not match`；`knowledgeScene` 不属于该类型时会报 `knowledgeType and knowledgeScene do not match`。
> -   `lite_document_qa`（极速问答）要求 `sinkType` 为 `BUILT_IN`，使用默认的 `DEFAULT` 会报 `Lite Rag only supports BUILT_IN sink type`。
> -   `visual_perception_qa` 和 `image_qa` 必须通过 `multimodalEmbeddingModelName` 指定多模态向量模型（如 `qwen3-vl-embedding`），否则报 `invalid multi embedding model`。
> -   `document` 类型下还有一个 `visual_document_qa`（图文并茂回复）场景，接口仍接受该取值，但控制台已不再提供该入口，不建议在新建知识库时使用。

图片问答

图片问答的请求体示例：

<a id="code-block-4"></a>

```json
{
  "name": "image-kb",
  "description": "图片问答知识库",
  "structureType": "unstructured",
  "knowledgeType": "image",
  "knowledgeScene": "image_qa",
  "sinkType": "BUILT_IN",
  "sourceType": "DATA_CENTER_FILE",
  "multimodalEmbeddingModelName": "qwen3-vl-embedding",
  "docIds": ["your-file-id"],
  "dataSources": [{ "sourceType": "DATA_CENTER_FILE" }]
}
```

创建并导入图片

创建图片问答知识库并导入图片文件（`knowledgeType=image`、`knowledgeScene=image_qa`，须 `sinkType=BUILT_IN` 并指定多模态向量模型）：

<a id="code-block-5"></a>

```bash
curl -X POST "https://${WORKSPACE_ID}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/create_v2" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "image-kb",
    "description": "图片问答知识库",
    "structureType": "unstructured",
    "knowledgeType": "image",
    "knowledgeScene": "image_qa",
    "sinkType": "BUILT_IN",
    "sourceType": "DATA_CENTER_FILE",
    "multimodalEmbeddingModelName": "qwen3-vl-embedding",
    "docIds": ["your-file-id"],
    "dataSources": [{"sourceType": "DATA_CENTER_FILE"}]
  }'
```

<a id="metadata-抽取配置"></a>

<a id="h-ragapi-create-index-metadata"></a>

## Metadata 抽取配置

创建知识库时，可用 `metaExtractColumns` 为文档生成元数据。在[请求体](#kb-in-metaExtractColumns)中展开该数组，查看字段定义。

提取文件名和产品名称

以下请求体片段与 `name`、`docIds` 等创建参数同级：

<a id="code-block-6"></a>

```json
{
  "metaExtractColumns": [
    {
      "key": "source_file_name",
      "desc": "源文件名",
      "type": "variable",
      "value": "file_name",
      "enableSearch": true,
      "enableLlm": true
    },
    {
      "key": "product_name",
      "desc": "产品名称",
      "type": "custom_prompt",
      "value": "文档主产品的产品名称，只提取一个完整产品名",
      "enableSearch": true,
      "enableLlm": true
    }
  ]
}
```

| `type` | `value` 说明 | 示例 |
| --- | --- | --- |
| `constant` | 为知识库中的所有文件设置相同的固定值 | `meta_test` |
| `variable` | 文件变量：`file_name` 表示文件名称，`cat_name` 表示文件所在类目的名称 | `file_name` |
| `custom_prompt` | 实体描述，大模型据此从每个文件中抽取相关信息 | `文档主产品的产品名称，只提取一个完整产品名` |
| `regular` | 用于匹配并提取文档内容的正则表达式 | `星澜 X1` |
| `keywords` | 预设关键词，多个关键词使用英文逗号分隔；仅返回文档中实际匹配的关键词 | `智能手机,续航,防水` |

> **说明**
>
> `enableSearch`、`enableLlm` 与查询时的 `metadata_filter` 作用不同。通过 API 调用应用时，如需按元数据过滤文档，应在 `rag_options` 中同时指定 `pipeline_ids` 和 `metadata_filter`，详见[应用调用参数](../../../_short/agent-and-workflow-application-api-reference-ab48d043a951dcb2.md)。索引构建完成后，可通过[查询文件详情](../rag-api-documents/rag-api-list-file-details.md) API 的 `meta_extract_info` 检查实际抽取结果。

<a id="响应字段"></a>

<a id="h-ragapi-create-index-dto"></a>

## 响应字段

<a id="kb-out-code"></a>

`code`string

响应码，成功时为 `Success`

<a id="kb-out-status_code"></a>

`status_code`integer

响应体中的业务状态码。HTTP 状态码请从响应状态行读取，操作是否成功请检查 `success`。

<a id="kb-out-success"></a>

`success`boolean

请求是否成功，成功时为 `true`

<a id="kb-out-message"></a>

`message`string

响应消息，成功时为 `success`

<a id="kb-out-request_id"></a>

`request_id`string

请求唯一标识，排查问题时请提供此 ID

<a id="kb-out-status"></a>

`status`string

请求状态，成功时为 `SUCCESS`

<a id="kb-out-data"></a>

`data`object

建库与导入任务信息。

子字段（5）

<a id="kb-out-data--pipelineId"></a>

`pipelineId`string

data.pipelineId

知识库 ID，后续接口的知识库标识均使用该值

<a id="kb-out-data--ingestionId"></a>

`ingestionId`string

data.ingestionId

本次导入任务 ID，可通过[查询导入任务状态](../rag-api-sync-jobs/rag-api-get-sync-job-status.md)接口跟踪导入进度

<a id="kb-out-data--status"></a>

`status`string

data.status

导入任务状态，创建成功时为 `PENDING`

<a id="kb-out-data--created_at"></a>

`created_at`integer

data.created\_at

知识库创建时间，Unix 毫秒时间戳

<a id="kb-out-data--updated_at"></a>

`updated_at`integer

data.updated\_at

知识库最近更新时间，Unix 毫秒时间戳

<a id="响应示例"></a>

<a id="h-ragapi-create-index-resp"></a>

## 响应示例

创建成功返回 200。

<a id="code-block-7"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "success": true,
  "message": "success",
  "data": {
    "pipelineId": "h6a85zj8oc",
    "ingestionId": "7f90991a5ec24ad28c8d309ac37e6dd3",
    "status": "PENDING",
    "created_at": 1783657930436,
    "updated_at": 1783657930436
  },
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "status": "SUCCESS"
}
```

<a id="错误码"></a>

<a id="h-ragapi-create-index-err"></a>

## 错误码

| HTTP 状态码 | 错误码（`code`） | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | `description` 超过 500 字符：`Required parameter(description length range[1-500]) missing or invalid, please check the request parameters.` |
| 400 | `Index.InvalidParameter` | `sourceType=DATA_CENTER_FILE` 时未传 `docIds` 或传入空数组；仅传 `categoryIds` 仍会报此错：`Required parameter(doc_ids) missing or invalid, please check the request parameters.` |
| 400 | `Index.InvalidParameter` | `sourceType=DATA_CENTER_CATEGORY` 时未传 `categoryIds`；仅传 `docIds` 或将类目参数误写为 `source_ids` 均会报此错：`Required parameter(source_ids) missing or invalid, please check the request parameters.` |
| 400 | `Index.InvalidParameter` | 未传顶层 `sourceType`，即使已传 `dataSources` 也会报此错：`Required parameter(data_sources) missing or invalid, please check the request parameters.` |
| 400 | `Index.InvalidParameter` | 所有提取方式都要求填写 `metaExtractColumns[].desc`。请检查是否缺失、为空字符串或仅包含空白字符。 |
| 400 | `Index.FileEmptyError` | `docIds` 中的文件 ID 不存在：`fetch empty file list from data center.` |
| 401 | `InvalidApiKey` | API Key 无效或缺失：`Invalid API-key provided.` |
| 400 | `Index.WikiEditionNotSupported` | 开启 Wiki 需要旗舰版或企业版。未指定规格时按标准版处理。 |
| 400 | `Index.WikiSceneNotSupported` | 开启 Wiki 时 `knowledgeScene` 不是 `basic_document_qa` |
| 400 | `Index.WikiConfigInvalid` | Wiki 配置键非法，如缺少 `extraction` 组、`synthesisModelId` 缺失或不在候选清单、`extractionGranularity` 取值非法、指令超长，按 `message` 里的字段名定位 |
| 400 | `Index.WikiAutoUpdateInvalid` | 开启 Wiki 时，必须将 `wikiAutoUpdate` 设为 `true`。省略、传 `null` 或传 `false` 均会触发此错误。 |
| 500 | `Index.GetAbdInstanceError` | 获取或初始化 ADB-PG 实例失败。此错误码无法区分实例不存在、权限不足和上游服务故障。先核对 `sinkInstanceId` 和 `sinkRegion`，再检查[服务关联角色](../../more/bailian-service-linked-role.md#7deade0402e0y)和实例状态。 |

> **警告**
>
> 缺少顶层 `sourceType` 导致的 400 可能同时留下同名空知识库。重试前请通过[查询知识库列表](rag-api-list-indices.md)检查并清理，避免积累重复空库。
