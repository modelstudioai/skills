# agent development api aimiaobi 2023 08 01 dir wonderful search data source

本页汇总 AiMiaoBi 2023-08-01 版本下「妙搜-数据源」目录的 11 个 OpenAPI 接口，覆盖数据集（Dataset）与数据集文档（DatasetDocument）的增删改查与语义检索能力。开发者可通过这组接口把企业自有文档或第三方搜索 API 接入百炼全妙应用（妙搜/妙笔），作为智能体的检索数据源。所有接口均为 POST 调用，需传入业务空间标识 `WorkspaceId`。

## 接口总览

| 分类 | 接口 | 说明 | RAM Action |
| --- | --- | --- | --- |
| 数据集 | [CreateDataset](../../raw/_short/api-aimiaobi-2023-08-01-createdataset-1f6c6af171e2174b.md) | 创建数据源 | `aimiaobi:CreateDataset` |
| 数据集 | GetDataset | 查询详情（含搜索配置） | `aimiaobi:GetDataset` |
| 数据集 | UpdateDataset | 更新描述、开关、三方搜索配置 | `aimiaobi:UpdateDataset` |
| 数据集 | ListDatasets | 分页查询，可返回配额用量 | `aimiaobi:ListDatasets` |
| 数据集 | DeleteDataset | 删除数据集 | `aimiaobi:DeleteDataset` |
| 文档 | AddDatasetDocument | 写入文档（文本/文件/多模态） | `aimiaobi:AddDatasetDocument` |
| 文档 | GetDatasetDocument | 按 DocUuid/DocId 查详情 | `aimiaobi:GetDatasetDocument` |
| 文档 | UpdateDatasetDocument | 修改标题、标签、类目、扩展字段 | `aimiaobi:UpdateDatasetDocument` |
| 文档 | ListDatasetDocuments | 条件过滤 + 分页列举 | `aimiaobi:ListDatasetDocuments` |
| 文档 | SearchDatasetDocuments | 语义检索召回 | `aimiaobi:SearchDatasetDocuments` |
| 文档 | DeleteDatasetDocument | 删除文档 | `aimiaobi:DeleteDatasetDocument` |

完整接口清单见 [妙搜-数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-dat-b6fd099985e274e6.md)。所有接口的资源类型均为「全部资源」，不支持资源级授权。

## 支持的数据集与文档类型

**DatasetType**（CreateDataset）：

- `CustomSemanticSearch`（默认）：自建语义索引，由用户上传文档构建数据集。
- `ThirdSearch`：三方搜索源，配置自有搜索 API，由平台代理调用。

**SearchDatasetEnable**（可见性开关）：`0` 全部关闭、`1` 仅妙搜可见、`2` 仅妙笔可见、`3` 妙搜与妙笔均可见（默认）。

**DocType**（[AddDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-adddatasetdocument-9b751b0f9ec6b91e.md)）：

| 取值 | 必填字段 | 说明 |
| --- | --- | --- |
| `plainText` | `Content` | 纯文本 |
| `richText` | `Content` | HTML 富文本 |
| `text` / `pdf` / `word` | `Url` | 文件，需公网可访问 |
| `image` | `Url` | gif、png、jpg、jpeg 等常见格式 |
| `video` | `Url` | MP4、AVI、WMV、MOV 等常见格式 |

富文本中内嵌的图片/视频通过 `MultimodalMedias`（`MediaType` = `image`/`video` + `FileUrl`）传入；文档本身即多模态文件时该字段留空，用 `DocType` + `Url` 指定。视频可附带 `Metadata.VideoShots`（分镜）与 `Metadata.AsrSentences`（语音/字幕），时间单位均为毫秒。

## 关键参数

### 数据集定位

- `WorkspaceId`：百炼业务空间唯一标识，形如 `llm-xxx`，除 UpdateDatasetDocument 外均为必填。
- `DatasetId`（integer/long）与 `DatasetName`（string，全局唯一）：多数接口二选一必填；DeleteDataset 仅接受 `DatasetId` 且为必填。
- 文档定位：`DocUuid`（系统生成，不建议自行传入）与 `DocId`（业务侧自定义唯一 ID）。

### 三方搜索配置（DatasetConfig.SearchSourceConfigs）

- `SearchSourceRequestConfig`：`Url`、`Method`、`ConnectTimeout`/`SocketTimeout`（毫秒）、`Headers`、`Params`、`PathParamsEnable`、`Body`。参数项支持 `ValueType`（默认 string）与 `ValueFormat`（`ValueType=time` 时生效）。
- `SearchSourceResponseConfig.JqNodes`：以 jq 风格路径映射响应，节点含 `Key`、`Type`（string/number/list/object/base）、`Path`，可嵌套子节点。
- `DemoQuery`：用于连通性验证的关键词；`Size`：默认请求/响应条数限制。
- `SearchSourceConfig`：`TagSearchEnable`、`TagGenerateEnable`、`MetadataKeyValueSearchEnable`、`MetadataKeyValueGenerateEnable`，控制标签与 metadata 是否参与检索/生成，默认均为 true。

### 检索接口

[SearchDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-searchdatasetdocuments-a4c30deb56fbfd19.md) 必填 `WorkspaceId` + `Query`，可选过滤条件包括 `CategoryUuids`、`Tags`、`DocTypes`、`DocUuids`/`DocIds`、`Extend1~3`、`CreateTimeStart/End`、`StartTime/EndTime`、`SearchMode`、`PageSize`。

- `IncludeContent`：是否返回正文，默认 `false`。
- 返回 `Data.Documents[]`，含 `Score`（相关性）、`SearchSource`/`SearchSourceName`/`SearchSourceType`。
- `document` 模式返回 `ChunkInfos[]`（文章下相关片段及其 `Score`）；`chunk` 模式直接返回 `Chunk` 字段。

### 列表接口

ListDatasetDocuments 支持 `Status`、`DocType`、`Title`、`Query`、类目/标签/扩展字段、时间区间等过滤，`PageNumber`/`PageSize`（默认 10）分页，并可用 `IncludeFields`（`content`、`chunks`）与 `ExcludeFields`（`content`）裁剪返回体。ListDatasets 的 `IncludeConfig=true` 时额外返回配额信息（`CustomSemanticSearchConfig`、`ThirdSearchConfig`）。

## 使用方式

典型接入流程：

1. `CreateDataset` 创建数据集，指定 `DatasetType` 与 `SearchDatasetEnable`；三方搜索源同时提交 `DatasetConfig`。
2. 自建索引场景下循环调用 `AddDatasetDocument` 灌入文档，用 `DocId` 保持业务侧幂等映射。
3. 通过 `GetDatasetDocument` 或 `ListDatasetDocuments` 轮询 `Status`，确认索引构建完成后再检索。
4. 智能体运行时调用 `SearchDatasetDocuments` 召回，按需开启 `IncludeContent` 获取正文供生成使用。
5. 内容变更用 `UpdateDatasetDocument`（仅元信息）或重新写入；下线用 `DeleteDatasetDocument` / `DeleteDataset`。

所有接口可在 OpenAPI Explorer 中直接调试并生成 SDK 示例，免去手工签名。响应统一包含 `RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode`；错误码见 [错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 限制与注意事项

- **配额**：ListDatasets 返回 `DocQuota`（文档总量）、`DocUsedQuota`、`DatasetQuota`/`DatasetUsedQuota`，自建索引与三方搜索分别计数（示例值分别为 1000 文档 / 3 数据集、2 数据集），实际以业务空间返回为准。
- **深分页**：ListDatasetDocuments 查询第 10000 条以上数据时必须传 `NextToken`。
- **公网可达**：`Url`、`FileUrl` 必须为公网可访问地址，否则文件解析与多模态入库会失败。
- **废弃字段**：`MultimodalIndexName`（AddDatasetDocument）、`Metadata.Text`、ListDatasetDocuments 的 `DatasetDescription` 均已废弃，不要在新代码中使用。
- **删除返回值**：DeleteDatasetDocument 的 `Data` 为被删除文档标识数组；DeleteDataset 无 `Data`。

> **注意**：`DisableHandleMultimodalMedia` 的语义与默认值在各文档中不一致——AddDatasetDocument 描述为「多模态数据是否落索引库，默认 true」，而 GetDataset 的 `DocumentHandleConfig.DisableHandleMultimodalMedia` 描述为「禁用多媒体文件处理逻辑，默认 false」，GetDatasetDocument 又表述为「当前记录是否落多模态索引库」。字段名带 Disable 前缀但释义相反，建议显式传值并以实际召回结果验证。

> **注意**：文档状态 `Status` 枚举不一致。GetDatasetDocument 仅列出 `100` 成功 / `0` 失败 / `1` 索引或排队中；ListDatasetDocuments 细化为 `1` 创建完成、`2` 文本索引完成、`3` 多模态索引完成、`100` 全量完成、`0` 失败。判断「可检索」应以 `100` 为准，中间态按 List 接口的细分理解。

> **注意**：`SearchSourceConfig` 下四个开关在 UpdateDataset 中为 `boolean`，在 GetDataset 返回中为 `string`（示例 `"true"`）。反序列化时需兼容两种类型。此外 GetDataset 的 `ConnectTimeout`/`SocketTimeout` 示例为 30/78 且未标单位，而 Create/Update 明确为毫秒（示例 3000），配置时按毫秒填写。

> **注意**：UpdateDatasetDocument 的 `WorkspaceId` 标注为「否」，与其他接口必填不一致；UpdateDataset 的返回体中出现 `NewsArticleResults` 文章列表结构，与更新语义无关，疑为文档复用残留。建议始终传入 `WorkspaceId`，并以 OpenAPI Explorer 的实际返回为准。

## 来源文档

- [妙搜-数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-dat-b6fd099985e274e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-search-data-source)
- [GetDataset](../../raw/_short/api-aimiaobi-2023-08-01-getdataset-22149b3781cffd5d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdataset)
- [UpdateDataset](../../raw/_short/api-aimiaobi-2023-08-01-updatedataset-84bb97dbcac8c8eb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatedataset)
- [DeleteDataset - 数据源-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletedataset-0ec7388963806422.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedataset)
- [AddDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-adddatasetdocument-9b751b0f9ec6b91e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-adddatasetdocument)
- [GetDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-getdatasetdocument-53e494d1732896c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdatasetdocument)
- [UpdateDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-updatedatasetdocument-20a215b97bba17aa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatedatasetdocument)
- [ListDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-listdatasetdocuments-ceeb17246b42816b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatasetdocuments)
- [SearchDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-searchdatasetdocuments-a4c30deb56fbfd19.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-searchdatasetdocuments)
- [DeleteDatasetDocument - 数据源-删除数据集文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedatasetdocument-c2d21ec292e79729.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedatasetdocument)
- [CreateDataset](../../raw/_short/api-aimiaobi-2023-08-01-createdataset-1f6c6af171e2174b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createdataset)
- [ListDatasets](../../raw/_short/api-aimiaobi-2023-08-01-listdatasets-0f50aee17fb84ace.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatasets)


