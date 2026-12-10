# agent development api aimiaobi 2023 08 01 dir wonderful search data source

妙搜数据源 API（AiMiaoBi `2023-08-01`）提供数据集（Dataset）与数据集文档（DatasetDocument）的全生命周期管理能力，是百炼全妙解决方案中为妙搜、妙笔提供检索信源的基础接口。开发者可通过该组 API 创建自建语义索引数据集或接入三方搜索 API，上传/更新/删除文档，并执行语义检索。所有接口均为 POST 请求，通过 RAM Action（`aimiaobi:*`）授权，可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 接口总览

完整接口清单见 [妙搜-数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-dat-b6fd099985e274e6.md)，按资源分为两组：

### 数据集管理

| 接口 | 功能 | RAM Action |
| --- | --- | --- |
| CreateDataset | 创建数据集 | `aimiaobi:CreateDataset` |
| GetDataset | 查询数据集详情 | `aimiaobi:GetDataset` |
| UpdateDataset | 更新数据集配置 | `aimiaobi:UpdateDataset` |
| ListDatasets | 分页查询数据集列表（含配额信息） | `aimiaobi:ListDatasets` |
| DeleteDataset | 删除数据集 | `aimiaobi:DeleteDataset` |

### 数据集文档管理

| 接口 | 功能 | RAM Action |
| --- | --- | --- |
| AddDatasetDocument | 添加文档到数据集 | `aimiaobi:AddDatasetDocument` |
| GetDatasetDocument | 获取单篇文档详情 | `aimiaobi:GetDatasetDocument` |
| UpdateDatasetDocument | 修改文档元信息（标题、标签、类目、扩展字段） | `aimiaobi:UpdateDatasetDocument` |
| ListDatasetDocuments | 按条件分页查询文档列表 | `aimiaobi:ListDatasetDocuments` |
| SearchDatasetDocuments | 语义搜索文档 | `aimiaobi:SearchDatasetDocuments` |
| DeleteDatasetDocument | 删除文档 | `aimiaobi:DeleteDatasetDocument` |

所有接口的资源类型均为"全部资源"（不支持资源级授权），无条件关键字和关联操作。

## 数据集类型与关键参数

### DatasetType（两种数据源模式）

根据 [CreateDataset](../../raw/_short/api-aimiaobi-2023-08-01-createdataset-1f6c6af171e2174b.md)：

- **`CustomSemanticSearch`**（默认）：自建语义索引，用户上传文档构建数据集。
- **`ThirdSearch`**：三方搜索源，配置用户自己的搜索 API，需在 `DatasetConfig.SearchSourceConfigs` 中定义请求/响应映射。

### 通用参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，形如 `llm-xxx`。
- `DatasetName`（string）：数据集名称，**全局唯一**；创建时必填。多数接口支持 `DatasetId` / `DatasetName` 二选一定位数据集。
- `SearchDatasetEnable`（integer）：可见性开关——`0` 全部关闭、`1` 仅妙搜可见、`2` 仅妙笔可见、`3` 妙搜&妙笔均可见（默认）。
- `AccessLevel`：开放级别，如 `private`。

### 三方搜索配置（ThirdSearch）

`SearchSourceConfigs[]` 核心结构：

- `SearchSourceRequestConfig`：`Url`、`Method`、`ConnectTimeout` / `SocketTimeout`（毫秒）、`Headers[]`、`Params[]`（path 参数，配合 `PathParamsEnable`）、`Body`。Header/Param 支持 `ValueType`（默认 string，`time` 类型时可配 `ValueFormat`）。
- `SearchSourceResponseConfig.JqNodes[]`：以 jq 风格路径（`Key` / `Type` / `Path`）递归解析响应 JSON，`Type` 取值 `string`、`number`、`list`、`object`、`base`。
- `DemoQuery`：用于验证 API 可用性的测试关键词；`Size`：默认请求/响应条数限制。

### 搜索行为配置（SearchSourceConfig）

控制哪些内容参与搜索与生成，默认均为 `true`：`TagSearchEnable`、`TagGenerateEnable`、`MetadataKeyValueSearchEnable`、`MetadataKeyValueGenerateEnable`。

> **注意**：这组开关在 [GetDataset](../../raw/_short/api-aimiaobi-2023-08-01-getdataset-22149b3781cffd5d.md) 返回中标注为 string 类型（示例值 `"true"`），而 [UpdateDataset](../../raw/_short/api-aimiaobi-2023-08-01-updatedataset-84bb97dbcac8c8eb.md) 请求中标注为 boolean。序列化时建议按各自文档的类型处理，或以实际调试结果为准。

## 文档管理

### 支持的文档类型（DocType）

[AddDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-adddatasetdocument-9b751b0f9ec6b91e.md) 支持：

| DocType | 说明 | 必选字段 |
| --- | --- | --- |
| `plainText` | 纯文本 | `Content` |
| `richText` | 富文本（HTML） | `Content` |
| `text` | 文本文件 | `Url` |
| `pdf` / `word` | 文档文件 | `Url` |
| `image` | 图片（gif/png/jpg/jpeg 等常见格式） | `Url` |
| `video` | 视频（MP4/AVI/WMV/MOV 等常见格式） | `Url` |

`Url` 必须为公网可访问地址。富文本内嵌的图片/视频通过 `MultimodalMedias[]`（`MediaType` + `FileUrl`）传入以便搜索召回；文档本身即多模态数据时该字段留空，用 `DocType` + `Url` 指定。

### 文档标识与元信息

- `DocUuid`：系统生成的唯一 ID，**不建议自行传入**；`DocId`：业务侧自定义唯一 ID。查询/删除时二者均可用于定位。
- `Metadata`：支持 `VideoShots[]`（分镜，起止时间毫秒）、`AsrSentences[]`（语音/字幕）、`KeyValues[]`（键值对 metadata）。`Metadata.Text` 与 `MultimodalIndexName` 已废弃，勿使用。
- `Tags[]`、`CategoryUuid`、`Extend1~3`：可用于过滤和搜索的标签、类目与扩展字段。

### 文档状态（Status）

[ListDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-listdatasetdocuments-ceeb17246b42816b.md) 定义了完整的索引构建状态机：`1` 创建完成 → `2` 文本索引构建完成 → `3` 多模态索引构建完成 → `100` 全量构建完成；`0` 表示失败。

> **注意**：GetDatasetDocument 中的 Status 描述较简略（`1` 被写作"索引或排队中"），与 ListDatasetDocuments 的分阶段定义不一致，建议以后者的五态定义为准。文档上传后需等待 `Status=100` 才能保证完整可检索。

## 搜索接口

[SearchDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-searchdatasetdocuments-a4c30deb56fbfd19.md) 关键参数：

- `Query`（必填）：搜索内容；`WorkspaceId` 必填，`DatasetId` / `DatasetName` 二选一。
- `IncludeContent`：是否返回正文，默认 `false`。
- 过滤条件：`Tags`、`CategoryUuids`、`DocTypes`、`DocUuids` / `DocIds`、`Extend1~3`、`CreateTimeStart/End`、`StartTime/EndTime`。
- `SearchMode`：搜索模式（文档未给出枚举值，从返回结构推断存在 document / chunk 两种模式）。
- 返回结果含相关性 `Score`；document 模式返回文章维度的 `ChunkInfos[]`（片段+分数），chunk 模式直接返回 `Chunk` 字段。

## 使用方式

1. 获取 `WorkspaceId`，为 RAM 用户/角色授予对应 `aimiaobi:*` Action 权限。
2. `CreateDataset` 创建数据集（选择 `CustomSemanticSearch` 或 `ThirdSearch`）。
3. 自建索引模式下循环调用 `AddDatasetDocument` 上传文档，通过 `GetDatasetDocument` / `ListDatasetDocuments` 轮询 `Status` 直至 `100`。
4. 调用 `SearchDatasetDocuments` 检索，或在妙搜/妙笔应用中直接使用该数据集（受 `SearchDatasetEnable` 控制）。
5. 可在 OpenAPI Explorer 在线调试并自动生成 SDK 代码；错误码统一参见 AiMiaoBi `2023-08-01` 错误中心。

典型响应结构：`RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode` + 业务 `Data`。

## 限制与注意事项

- **配额限制**：`ListDatasets`（`IncludeConfig=true`）返回用量信息。示例配额：自建语义索引数据集上限 3 个、文档总量 1000 篇；三方搜索数据集上限 2 个。实际配额以接口返回为准。
- **深分页**：`ListDatasetDocuments` 查询第 10000 条以上数据时必须传 `NextToken`。
- **命名唯一性**：`DatasetName` 全局唯一，跨业务空间使用时需注意冲突。
- **废弃字段**：`MultimodalIndexName`、`Metadata.Text`（AddDatasetDocument）、`DatasetDescription`（ListDatasetDocuments 请求参数）均已废弃。
- **必填性差异**：`UpdateDatasetDocument` 的 `WorkspaceId` 标注为非必填，与其他接口（必填）不一致；`DeleteDataset` 仅接受 `DatasetId`（long，必填），不支持按名称删除。建议始终显式传入 `WorkspaceId`。

> **注意**：UpdateDataset 的返回参数中包含 `NewsArticleResults`（文章列表）字段，与"更新数据集"的语义不符，疑似文档复制错误；GetDataset 返回中超时示例值（30/78）与 CreateDataset 请求中的毫秒单位示例（3000）也不一致。集成时请以实际接口行为为准，超时参数按毫秒传入。

## 来源文档

- [妙搜-数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-dat-b6fd099985e274e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-search-data-source)
- [CreateDataset](../../raw/_short/api-aimiaobi-2023-08-01-createdataset-1f6c6af171e2174b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createdataset)
- [GetDataset](../../raw/_short/api-aimiaobi-2023-08-01-getdataset-22149b3781cffd5d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdataset)
- [UpdateDataset](../../raw/_short/api-aimiaobi-2023-08-01-updatedataset-84bb97dbcac8c8eb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatedataset)
- [ListDatasets](../../raw/_short/api-aimiaobi-2023-08-01-listdatasets-0f50aee17fb84ace.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatasets)
- [DeleteDataset - 数据源-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletedataset-0ec7388963806422.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedataset)
- [GetDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-getdatasetdocument-53e494d1732896c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdatasetdocument)
- [AddDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-adddatasetdocument-9b751b0f9ec6b91e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-adddatasetdocument)
- [UpdateDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-updatedatasetdocument-20a215b97bba17aa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatedatasetdocument)
- [ListDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-listdatasetdocuments-ceeb17246b42816b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatasetdocuments)
- [SearchDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-searchdatasetdocuments-a4c30deb56fbfd19.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-searchdatasetdocuments)
- [DeleteDatasetDocument - 数据源-删除数据集文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedatasetdocument-c2d21ec292e79729.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedatasetdocument)


