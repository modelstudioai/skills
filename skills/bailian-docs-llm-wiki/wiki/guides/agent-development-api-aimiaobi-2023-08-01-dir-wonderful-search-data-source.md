# agent development api aimiaobi 2023 08 01 dir wonderful search data source

妙搜数据源 API（AiMiaoBi `2023-08-01`）提供数据集（Dataset）与数据集文档（DatasetDocument）的全生命周期管理能力，是妙搜/妙笔检索增强场景的数据底座。开发者可通过该组接口创建自建语义索引或接入三方搜索 API，上传、更新、检索和删除文档，供上层智能体在搜索与生成时召回。所有接口均为 `POST` 请求，以 `WorkspaceId` 隔离业务空间。

## 接口总览

本目录共包含 11 个接口，分为「数据集管理」与「数据集文档管理」两类，完整清单见 [妙搜-数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-dat-b6fd099985e274e6.md)。

| 分类 | 接口 | 说明 | RAM Action / 访问级别 |
| --- | --- | --- | --- |
| 数据集 | CreateDataset | 创建数据集 | `aimiaobi:CreateDataset` / create |
| 数据集 | GetDataset | 查询详情 | `aimiaobi:GetDataset` / get |
| 数据集 | UpdateDataset | 更新配置 | `aimiaobi:UpdateDataset` / update |
| 数据集 | ListDatasets | 分页查询 + 配额用量 | `aimiaobi:ListDatasets` / list |
| 数据集 | DeleteDataset | 删除数据集 | `aimiaobi:DeleteDataset` / delete |
| 文档 | AddDatasetDocument | 添加文档 | `aimiaobi:AddDatasetDocument` / create |
| 文档 | GetDatasetDocument | 获取单篇文档 | `aimiaobi:GetDatasetDocument` / get |
| 文档 | UpdateDatasetDocument | 修改文档元信息 | `aimiaobi:UpdateDatasetDocument` / update |
| 文档 | ListDatasetDocuments | 条件过滤列表 | `aimiaobi:ListDatasetDocuments` / list |
| 文档 | SearchDatasetDocuments | 语义/关键词检索 | `aimiaobi:SearchDatasetDocuments` / list |
| 文档 | DeleteDatasetDocument | 删除文档 | `aimiaobi:DeleteDatasetDocument` / delete |

所有操作的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 数据集类型与关键参数

### DatasetType

创建时通过 `DatasetType` 指定数据集形态（见 [CreateDataset](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-createdataset.md)）：

- `CustomSemanticSearch`（默认）：自建语义索引，由用户上传文档构建数据集。
- `ThirdSearch`：三方搜索源，配置用户自己的搜索 API，由平台代理调用。

### 通用参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `WorkspaceId` | string | 必填，百炼业务空间唯一标识（形如 `llm-xxx`） |
| `DatasetName` | string | 数据集名称，**全局唯一**；多数接口中与 `DatasetId` 二选一必填 |
| `DatasetId` | integer / long | 数据集 ID，创建后由系统返回 |
| `DatasetDescription` | string | 控制台展示名称，建议传业务可读名称 |
| `AccessLevel` | string | 开放级别，如 `private` |

### SearchDatasetEnable（可见性开关）

控制数据集对上层产品的可见范围：

| 值 | 含义 |
| --- | --- |
| 0 | 全部关闭 |
| 1 | 仅妙搜可见 |
| 2 | 仅妙笔可见 |
| 3 | 妙搜 & 妙笔均可见（默认） |

### DatasetConfig

- `SearchSourceConfig`：控制标签与 metadata 是否参与检索/生成，四个开关默认均为 `true`：
  - `TagSearchEnable` / `TagGenerateEnable`
  - `MetadataKeyValueSearchEnable` / `MetadataKeyValueGenerateEnable`
- `SearchSourceConfigs[]`：仅 `ThirdSearch` 使用，定义三方 API：
  - `SearchSourceRequestConfig`：`Url`、`Method`、`ConnectTimeout`、`SocketTimeout`（毫秒）、`Headers[]`、`Params[]`、`PathParamsEnable`、`Body`。Header/Param 支持 `ValueType`（默认 `string`，可为 `time`）与 `ValueFormat`（`ValueType=time` 时生效）。
  - `SearchSourceResponseConfig.JqNodes[]`：以 jq 风格路径映射响应字段，节点含 `Key`、`Type`（`string`/`number`/`list`/`object`/`base`）、`Path`，支持多层嵌套 `JqNodes`。
  - `DemoQuery`：用于连通性验证的关键词；`Size`：默认请求/响应条数限制。
- `DocumentHandleConfig.DisableHandleMultimodalMedia`：禁用多媒体文件处理逻辑，默认 `false`。

> **注意**：`SearchSourceConfig` 中四个开关的类型在不同文档中不一致——[GetDataset](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-getdataset.md) 返回参数标注为 `string`（示例 `"true"`），而 [UpdateDataset](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-updatedataset.md) 请求参数标注为 `boolean`。集成时建议按布尔语义处理，并对字符串形式做兼容解析。

## 文档模型与状态

### DocType 与必填字段

添加文档时（[AddDatasetDocument](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-adddatasetdocument.md)）根据 `DocType` 决定必填内容：

| DocType | 必填 | 说明 |
| --- | --- | --- |
| `plainText` | `Content` | 纯文本 |
| `richText` | `Content` | 富文本 HTML |
| `text` / `pdf` / `word` | `Url` | 文件类，URL 需公网可访问 |
| `image` | `Url` | gif、png、jpg、jpeg 等常见格式 |
| `video` | `Url` | MP4、AVI、WMV、MOV 等常见格式 |

其他常用字段：`Title`、`Summary`、`PubTime`（`yyyy-MM-dd HH:mm:ss`）、`SourceFrom`、`DocId`（业务侧唯一 ID）、`CategoryUuid`、`Tags[]`、`Extend1~3`（自定义扩展字段，可用于过滤）。

`DocUuid` 与 `MultimodalMedias[].MediaId` 由系统自动生成，**不建议手动传入**。

### 多模态与 Metadata

- `MultimodalMedias[]`：仅当富文本等文档内嵌图片/视频时传入（`MediaType` 取 `image`/`video`，`FileUrl` 公网可访问），以便搜索接口召回；若文档本身即多模态文件，此字段留空，用 `DocType` + `Url` 指定。
- `Metadata.KeyValues[]`：key-value 结构元数据，参与搜索/生成受 `SearchSourceConfig` 开关控制。
- `Metadata.VideoShots[]` / `AsrSentences[]`：视频分镜与语音字幕，时间单位为**毫秒**。

> **注意**：`DisableHandleMultimodalMedia` 的默认值描述存在冲突：AddDatasetDocument 中标注「默认 true」，而 GetDataset 的 `DocumentHandleConfig.DisableHandleMultimodalMedia` 标注「默认为 false」。两者作用域不同（单条记录 vs 数据集级），实际行为请以线上返回为准，建议显式传值。此外 `MultimodalIndexName` 与 `Metadata.Text` 已标记为废弃字段，新接入请勿使用。

### 文档状态 Status

> **注意**：`Status` 枚举在两份文档中定义不同。[GetDatasetDocument](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-getdatasetdocument.md) 仅列出 `100`（成功）、`0`（失败）、`1`（索引或排队中）；[ListDatasetDocuments](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-listdatasetdocuments.md) 给出更细粒度：`1` 创建完成、`2` 文本索引构建完成、`3` 多模态索引构建完成、`100` 全量构建完成、`0` 失败。判断「可检索」应以 `100` 为准，中间态请兼容处理。

## 使用方式

### 典型流程

1. `CreateDataset` 创建数据集，拿到 `DatasetId`。
2. `AddDatasetDocument` 批量写入文档（异步建索引）。
3. 轮询 `GetDatasetDocument` 或 `ListDatasetDocuments`（按 `Status=100` 过滤）确认索引就绪。
4. `SearchDatasetDocuments` 执行检索，将结果注入智能体上下文。
5. 需要变更时用 `UpdateDatasetDocument` / `UpdateDataset`，下线用 `DeleteDatasetDocument` / `DeleteDataset`。

### 检索接口要点

`SearchDatasetDocuments` 必填 `WorkspaceId` 与 `Query`，`DatasetId`/`DatasetName` 二选一：

- `IncludeContent`：是否返回正文，默认 `false`（减小响应体积）。
- `SearchMode`：影响返回结构——document 模式返回 `Documents[].ChunkInfos[]`（文章维度相关片段列表），chunk 模式返回 `Documents[].Chunk`。
- 过滤维度：`CategoryUuids`、`Tags`、`DocTypes`、`DocUuids`、`DocIds`、`Extend1~3`、`CreateTimeStart/End`、`StartTime/EndTime`。
- 返回中的 `Score` 为相关性分值，`SearchSourceType`/`SearchSource`/`SearchSourceName` 标识命中信源，便于区分自建索引与三方 API 结果。

### 列表与分页

`ListDatasets` 与 `ListDatasetDocuments` 均支持 `PageNumber`（默认 1）+ `PageSize`（默认 10），返回 `TotalCount`。

- `ListDatasets` 传 `IncludeConfig=true` 才返回配置与用量信息（默认不返回）。
- `ListDatasetDocuments` 用 `IncludeFields`（如 `content`、`chunks`、`metadata`）与 `ExcludeFields` 控制字段裁剪。
- 深翻页：查询第 10000 条以上数据时**必须传 `NextToken`**。

### 响应约定

统一返回 `RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode`。判断成功请以 `Success=true` 为准，不要依赖 `Code`（正常返回示例中 `Code` 为 `NoData` 而 `Message` 为 `success`）。错误码参见 AiMiaoBi `2023-08-01` 错误中心。

## 限制与注意事项

- **命名唯一性**：`DatasetName` 全局唯一，跨业务空间也需避免重名；推荐以 `DatasetId` 作为长期引用键。
- **配额**：`ListDatasets` 返回两类配额，需据此做容量规划：
  - `CustomSemanticSearchConfig`：`DocQuota`（总文档配额，示例 1000）、`DocUsedQuota`、`DatasetQuota`（示例 3）、`DatasetUsedQuota`。
  - `ThirdSearchConfig`：`DatasetQuota`（示例 2）、`DatasetUsedQuota`。
  - 单个数据集的已上传文档数见 `DocUsedQuota` 字段。
- **公网可达**：文档 `Url` 与多模态 `FileUrl` 必须公网可访问，内网地址会导致抓取失败（`Status=0`）。
- **超时配置**：三方搜索的 `ConnectTimeout`/`SocketTimeout` 单位为毫秒，示例值 3000；过短会造成召回缺失。
- **权限**：所有接口不支持资源级授权，RAM 策略中 `Resource` 只能写 `*`，需通过业务空间与 `AccessLevel` 做隔离。
- **废弃字段**：`MultimodalIndexName`、`Metadata.Text`、`ListDatasetDocuments.DatasetDescription` 均已废弃，勿在新代码中使用。
- **UpdateDataset 返回结构异常**：其返回参数中出现 `NewsArticleResults`（文章列表）字段，与「更新数据集」语义不符，疑为文档复用残留，集成时不要依赖该字段。

## 来源文档

- [妙搜-数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-dat-b6fd099985e274e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-search-data-source)
- [CreateDataset](../../raw/_short/api-aimiaobi-2023-08-01-createdataset-1f6c6af171e2174b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createdataset)
- [GetDataset](../../raw/_short/api-aimiaobi-2023-08-01-getdataset-22149b3781cffd5d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdataset)
- [ListDatasets](../../raw/_short/api-aimiaobi-2023-08-01-listdatasets-0f50aee17fb84ace.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatasets)
- [DeleteDataset - 数据源-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletedataset-0ec7388963806422.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedataset)
- [AddDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-adddatasetdocument-9b751b0f9ec6b91e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-adddatasetdocument)
- [GetDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-getdatasetdocument-53e494d1732896c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdatasetdocument)
- [UpdateDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-updatedatasetdocument-20a215b97bba17aa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatedatasetdocument)
- [ListDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-listdatasetdocuments-ceeb17246b42816b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatasetdocuments)
- [SearchDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-searchdatasetdocuments-a4c30deb56fbfd19.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-searchdatasetdocuments)
- [DeleteDatasetDocument - 数据源-删除数据集文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedatasetdocument-c2d21ec292e79729.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedatasetdocument)
- [UpdateDataset](../../raw/_short/api-aimiaobi-2023-08-01-updatedataset-84bb97dbcac8c8eb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatedataset)


