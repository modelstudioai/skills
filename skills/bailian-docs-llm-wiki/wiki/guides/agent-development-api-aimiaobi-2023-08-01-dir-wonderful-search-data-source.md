# agent development api aimiaobi 2023 08 01 dir wonderful search data source

本页汇总 AiMiaoBi（2023-08-01）「妙搜-数据源」目录下的全部 OpenAPI，覆盖数据集（Dataset）与数据集文档（DatasetDocument）两类资源的增删改查与检索能力。数据源既支持上传文档自建语义索引（`CustomSemanticSearch`），也支持接入用户自有搜索 API（`ThirdSearch`），检索结果可供妙搜、妙笔等上层应用消费。所有接口均为 POST 调用，以 `WorkspaceId` 定位百炼业务空间。

## 接口清单

完整目录见 [妙搜-数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-dat-b6fd099985e274e6.md)。

| 资源 | 接口 | 用途 | RAM Action |
| --- | --- | --- | --- |
| 数据集 | CreateDataset | 创建数据集 | `aimiaobi:CreateDataset` |
| 数据集 | GetDataset | 查询详情（含配置） | `aimiaobi:GetDataset` |
| 数据集 | UpdateDataset | 更新描述/开关/配置 | `aimiaobi:UpdateDataset` |
| 数据集 | ListDatasets | 分页查询、查配额 | `aimiaobi:ListDatasets` |
| 数据集 | DeleteDataset | 删除数据集 | `aimiaobi:DeleteDataset` |
| 文档 | AddDatasetDocument | 写入文档 | `aimiaobi:AddDatasetDocument` |
| 文档 | GetDatasetDocument | 查询单篇文档 | `aimiaobi:GetDatasetDocument` |
| 文档 | UpdateDatasetDocument | 更新标题/标签/类目/扩展字段 | `aimiaobi:UpdateDatasetDocument` |
| 文档 | ListDatasetDocuments | 条件分页列举文档 | `aimiaobi:ListDatasetDocuments` |
| 文档 | SearchDatasetDocuments | 语义/信源检索 | `aimiaobi:SearchDatasetDocuments` |
| 文档 | DeleteDatasetDocument | 删除文档 | `aimiaobi:DeleteDatasetDocument` |

所有操作的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 数据集类型与关键参数

### DatasetType

- `CustomSemanticSearch`（默认）：自建语义索引，通过 AddDatasetDocument 上传文档构建。
- `ThirdSearch`：三方搜索源，配置用户自有搜索 API。

### CreateDataset 核心参数

参见 [CreateDataset](../../raw/_short/api-aimiaobi-2023-08-01-createdataset-1f6c6af171e2174b.md)。

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `WorkspaceId` | 是 | 百炼业务空间标识，形如 `llm-xxx` |
| `DatasetName` | 是 | **全局唯一**，作为业务侧标识使用 |
| `DatasetType` | 否 | 见上文，默认 `CustomSemanticSearch` |
| `DatasetDescription` | 否 | 控制台展示名称，建议填业务可读名 |
| `SearchDatasetEnable` | 否 | 0 全关；1 仅妙搜可见；2 仅妙笔可见；3 两者可见（默认） |
| `DatasetConfig` | 否 | 搜索配置，含 `SearchSourceConfigs`、`SearchSourceConfig` |

### 三方搜索源配置（DatasetConfig.SearchSourceConfigs[]）

- `DemoQuery`：可命中的验证关键词；`Size`：默认请求/响应条数限制（示例 10）。
- `SearchSourceRequestConfig`：`Url`、`Method`、`ConnectTimeout` / `SocketTimeout`（毫秒，示例 3000）、`Headers[]`、`Params[]`（path 参数，配合 `PathParamsEnable`）、`Body`。
  - Header/Param 项统一为 `Name` / `ValueType`（默认 string）/ `ValueFormat`（仅 `ValueType=time` 生效）/ `Value`。
- `SearchSourceResponseConfig.JqNodes`：以 jq 风格路径映射响应字段，节点含 `Key`、`Type`（`string`/`number`/`list`/`object`/`base`）、`Path`（如 `.title`），支持多层嵌套 `JqNodes`。
- `SearchSourceConfig`：`TagSearchEnable`、`TagGenerateEnable`、`MetadataKeyValueSearchEnable`、`MetadataKeyValueGenerateEnable`，均默认 `true`，分别控制标签与 metadata keyValue 是否参与检索/生成。

> **注意**：`SearchSourceConfig` 的四个开关在 [UpdateDataset](../../raw/_short/api-aimiaobi-2023-08-01-updatedataset-84bb97dbcac8c8eb.md) 中标注为 `boolean`，而 [GetDataset](../../raw/_short/api-aimiaobi-2023-08-01-getdataset-22149b3781cffd5d.md) 返回示例中为字符串 `"true"`。解析响应时请做兼容处理。

## 文档写入与字段约定

`AddDatasetDocument` 以 `Document` 对象（必填）承载内容，数据集通过 `DatasetId` 或 `DatasetName` 定位。

### DocType 与必填字段

| DocType | 说明 | 必填内容 |
| --- | --- | --- |
| `plainText` | 纯文本 | `Content` |
| `richText` | 富文本 HTML | `Content` |
| `text` | 文本文件 | `Url` |
| `pdf` / `word` | 文档文件 | `Url` |
| `image` | 图片（gif/png/jpg/jpeg 等） | `Url` |
| `video` | 视频（MP4/AVI/WMV/MOV 等） | `Url` |

`Url`、`MultimodalMedias[].FileUrl` 均需公网可访问。

### 其他要点

- `DocUuid`、`MultimodalMedias[].MediaId` 由系统生成，**不建议自行传入**；业务侧唯一键请使用 `DocId`。
- `MultimodalMedias` 仅用于富文本等文档内嵌的图片/视频（`MediaType` 取 `image`/`video`）；文档本身即多模态时该字段留空，用 `DocType` + `Url` 指定。
- `Metadata` 支持 `VideoShots`（分镜，`StartTime`/`EndTime` 毫秒 + `Text`）、`AsrSentences`（语音/字幕）、`KeyValues`（键值型元数据）。
- 业务自定义维度：`CategoryUuid`、`Tags[]`、`Extend1~3`，可用于后续过滤检索。

> **注意**：`Document.MultimodalIndexName` 与 `Metadata.Text` 已标注废弃；`ListDatasetDocuments` 的 `DatasetDescription` 亦为废弃参数，新接入请勿使用。

> **注意**：`DisableHandleMultimodalMedia` 的默认值在文档间不一致——AddDatasetDocument 描述为「默认 true」，而 GetDataset 的 `DocumentHandleConfig.DisableHandleMultimodalMedia` 描述为「默认为 false」。涉及多模态落库行为时建议显式传值，不要依赖默认。

## 检索与列举

### SearchDatasetDocuments

- 必填：`WorkspaceId`、`Query`；`DatasetId` 与 `DatasetName` 二选一必填。
- 过滤：`CategoryUuids`、`Tags`、`DocTypes`、`DocUuids`、`DocIds`、`Extend1~3`、`CreateTimeStart/End`、`StartTime/EndTime`。
- 输出控制：`IncludeContent`（默认 `false`，不返回正文）、`PageSize`、`SearchMode`。
- 返回 `Data.Documents[]`，含 `Score`、`SearchSource`/`SearchSourceName`/`SearchSourceType`；`document` 模式返回 `ChunkInfos[]`（片段 + 分数），`chunk` 模式返回顶层 `Chunk`。

### ListDatasetDocuments

- `DatasetId` / `DatasetName` 二选一必填；支持 `Query`、`Title`、`Status`、`DocType`、类目/标签/扩展字段、时间区间等过滤。
- 字段裁剪：`IncludeFields`（`content`、`chunks`）、`ExcludeFields`（`content`）。
- 分页：`PageNumber` + `PageSize`（默认 10）；**超过第 10000 条数据必须传 `NextToken`**。

> **注意**：文档状态 `Status` 的枚举口径不统一。[GetDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-getdatasetdocument-53e494d1732896c8.md) 仅列出 `100` 成功 / `0` 失败 / `1` 索引或排队中，而 [ListDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-listdatasetdocuments-ceeb17246b42816b.md) 细分为 `1` 创建完成、`2` 文本索引完成、`3` 多模态索引完成、`100` 全量完成、`0` 失败。判断「可检索」建议以 `100` 为准，中间态按细分枚举理解。

## 典型调用流程

1. `CreateDataset` 创建数据集（选定 `DatasetType`，设置 `SearchDatasetEnable`）。
2. 自建索引场景：循环 `AddDatasetDocument` 写入文档；用 `GetDatasetDocument` / `ListDatasetDocuments` 轮询 `Status` 直至 `100`。
3. 三方搜索场景：在 `DatasetConfig.SearchSourceConfigs` 中配置请求与 jq 响应映射，用 `DemoQuery` 验证连通性。
4. `SearchDatasetDocuments` 验证召回效果，按需开启 `IncludeContent` 或 chunk 模式。
5. 运维：`ListDatasets`（`IncludeConfig=true`）查看配额用量，`UpdateDataset` / `UpdateDatasetDocument` 调整配置与元数据，`DeleteDatasetDocument` / `DeleteDataset` 清理。

## 配额与限制

`ListDatasets` 在 `IncludeConfig=true` 时返回用量信息（示例值，实际以业务空间配额为准）：

- `CustomSemanticSearchConfig`：`DocQuota` 1000、`DocUsedQuota`、`DatasetQuota` 3、`DatasetUsedQuota`。
- `ThirdSearchConfig`：`DatasetQuota` 2、`DatasetUsedQuota`。
- 单数据集已上传文档数见 `DocUsedQuota`；`AccessLevel`（如 `private`）与 `Administrators` 表示开放级别与管理员。

其他约束：

- `DatasetName` 全局唯一，创建前建议先用 `ListDatasets` 校验。
- 深分页限制：`ListDatasetDocuments` 第 10000 条以上必须使用 `NextToken`。
- 三方搜索超时以毫秒配置，示例连接/读超时均为 3000ms，需与自有 API 的响应能力匹配。

## 响应结构与错误处理

统一响应包络：`RequestId`、`Success`（true/false）、`Code`（如 `NoData`）、`Message`、`HttpStatusCode`（200），业务数据在 `Data` 中。分页接口额外返回 `PageNumber`、`PageSize`、`TotalCount`。

- `DeleteDataset` 仅返回包络；`DeleteDatasetDocument` 的 `Data` 为被删除文档标识数组。
- 判断成功请同时校验 `Success` 与 `HttpStatusCode`，不要仅依赖 `Code`（成功示例中 `Code` 亦可能为 `NoData`）。
- 错误码统一查阅 AiMiaoBi 2023-08-01 错误中心；可在 OpenAPI Explorer 中直接调试并生成 SDK 示例，免去手工签名。

> **注意**：`UpdateDataset` 的返回参数表中出现 `NewsArticleResults`（文章列表）字段，与「更新数据集」的语义不符，疑为文档复用残留；实现时请以实际响应为准，不要依赖该字段。此外 `DatasetId` 在多数接口标注为 `integer`，在 `DeleteDataset` / `DeleteDatasetDocument` 中标注为 `long`，建议统一按 64 位整型处理。

## 来源文档

- [妙搜-数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-dat-b6fd099985e274e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-search-data-source)
- [CreateDataset](../../raw/_short/api-aimiaobi-2023-08-01-createdataset-1f6c6af171e2174b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createdataset)
- [UpdateDataset](../../raw/_short/api-aimiaobi-2023-08-01-updatedataset-84bb97dbcac8c8eb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatedataset)
- [DeleteDataset - 数据源-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletedataset-0ec7388963806422.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedataset)
- [AddDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-adddatasetdocument-9b751b0f9ec6b91e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-adddatasetdocument)
- [GetDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-getdatasetdocument-53e494d1732896c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdatasetdocument)
- [UpdateDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-updatedatasetdocument-20a215b97bba17aa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatedatasetdocument)
- [ListDatasets](../../raw/_short/api-aimiaobi-2023-08-01-listdatasets-0f50aee17fb84ace.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatasets)
- [SearchDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-searchdatasetdocuments-a4c30deb56fbfd19.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-searchdatasetdocuments)
- [DeleteDatasetDocument - 数据源-删除数据集文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedatasetdocument-c2d21ec292e79729.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedatasetdocument)
- [ListDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-listdatasetdocuments-ceeb17246b42816b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatasetdocuments)
- [GetDataset](../../raw/_short/api-aimiaobi-2023-08-01-getdataset-22149b3781cffd5d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdataset)


