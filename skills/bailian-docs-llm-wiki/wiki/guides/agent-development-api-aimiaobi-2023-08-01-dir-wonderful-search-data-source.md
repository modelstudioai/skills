# agent development api aimiaobi 2023 08 01 dir wonderful search data source

妙搜数据源 API（AiMiaoBi `2023-08-01`）提供数据集（Dataset）与数据集文档（DatasetDocument）的全生命周期管理能力，是百炼全妙解决方案中为妙搜、妙笔提供检索信源的底层接口。开发者可通过该组 API 上传自建文档构建语义索引，或接入自有搜索 API 作为三方信源，并通过搜索接口召回结果供上层应用消费。完整接口清单见 [妙搜-数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-dat-b6fd099985e274e6.md)。

## 接口总览

| 分类 | 接口 | 说明 | RAM Action |
| --- | --- | --- | --- |
| 数据集管理 | CreateDataset | 创建数据集 | `aimiaobi:CreateDataset` |
| | GetDataset | 查询详情 | `aimiaobi:GetDataset` |
| | UpdateDataset | 更新配置 | `aimiaobi:UpdateDataset` |
| | ListDatasets | 分页查询列表及配额 | `aimiaobi:ListDatasets` |
| | DeleteDataset | 删除数据集 | `aimiaobi:DeleteDataset` |
| 文档管理 | AddDatasetDocument | 添加文档 | `aimiaobi:AddDatasetDocument` |
| | GetDatasetDocument | 获取单篇文档 | `aimiaobi:GetDatasetDocument` |
| | UpdateDatasetDocument | 修改文档元信息 | `aimiaobi:UpdateDatasetDocument` |
| | ListDatasetDocuments | 条件筛选文档列表 | `aimiaobi:ListDatasetDocuments` |
| | SearchDatasetDocuments | 语义/关键词搜索 | `aimiaobi:SearchDatasetDocuments` |
| | DeleteDatasetDocument | 删除文档 | `aimiaobi:DeleteDatasetDocument` |

所有接口均为 `POST` 请求，资源类型为「全部资源」（不支持资源级授权），可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 支持的数据集类型与功能

### DatasetType

- **CustomSemanticSearch**（默认）：自建语义索引。用户上传文档，平台自动构建文本索引与多模态索引。
- **ThirdSearch**：三方搜索源。通过 `DatasetConfig.SearchSourceConfigs` 配置自有搜索 API，由平台代理调用。

### SearchDatasetEnable（可见性开关）

| 值 | 含义 |
| --- | --- |
| 0 | 全部关闭 |
| 1 | 仅妙搜可见 |
| 2 | 仅妙笔可见 |
| 3 | 妙搜 & 妙笔均可见（默认） |

### 支持的文档类型（DocType）

| DocType | 必填字段 | 说明 |
| --- | --- | --- |
| `plainText` | Content | 纯文本 |
| `richText` | Content | HTML 富文本 |
| `text` | Url | 文本文件 |
| `pdf` / `word` | Url | 文档文件 |
| `image` | Url | gif、png、jpg、jpeg 等常见图片格式 |
| `video` | Url | MP4、AVI、WMV、MOV 等常见视频格式 |

Url 必须为公网可访问地址。富文本内嵌的图片/视频可通过 `MultimodalMedias` 传入以便被搜索召回；文档本身即多模态文件时该字段留空，用 `DocType + Url` 指定即可。详见 [AddDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-adddatasetdocument-9b751b0f9ec6b91e.md)。

## 关键参数

### 通用参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，形如 `llm-xxx`。
- `DatasetId`（integer）与 `DatasetName`（string）：多数接口二选一必填；`DatasetName` 全局唯一。
- `DocUuid`（系统生成，不建议自行传入）与 `DocId`（业务侧自定义 ID）：文档双标识体系。

### CreateDataset 核心参数

参见 [CreateDataset](../../raw/_short/api-aimiaobi-2023-08-01-createdataset-1f6c6af171e2174b.md)：

- `DatasetName`（必填）、`DatasetDescription`（控制台展示名，建议传业务可读名称）。
- `DatasetConfig.SearchSourceConfigs[]`：三方搜索 API 定义。
  - `DemoQuery`：验证连通性的测试关键词；`Size`：默认请求/响应条数限制。
  - `SearchSourceRequestConfig`：`Url`、`Method`、`ConnectTimeout`/`SocketTimeout`（毫秒）、`Headers[]`、`Params[]`（path 参数，配合 `PathParamsEnable`）、`Body`。
  - `SearchSourceResponseConfig.JqNodes[]`：以 jq 风格路径解析响应，节点含 `Key`、`Type`（string/number/list/object/base）、`Path`，支持嵌套子节点。
- `SearchSourceConfig`：控制标签与 metadata 是否参与搜索/生成——`TagSearchEnable`、`TagGenerateEnable`、`MetadataKeyValueSearchEnable`、`MetadataKeyValueGenerateEnable`，默认均为 true。

> **注意**：`SearchSourceConfig` 各开关在 [GetDataset](../../raw/_short/api-aimiaobi-2023-08-01-getdataset-22149b3781cffd5d.md) 返回中标注为 string 类型（值为 `"true"`），而 [UpdateDataset](../../raw/_short/api-aimiaobi-2023-08-01-updatedataset-84bb97dbcac8c8eb.md) 请求中标注为 boolean。集成时建议按 boolean 传入并对返回值做兼容解析。

### AddDatasetDocument 文档结构

- 基础字段：`Title`、`Content`、`Summary`、`Url`、`PubTime`（`yyyy-MM-dd HH:mm:ss`）、`SourceFrom`。
- `Metadata`：`KeyValues[]`（key-value 结构化元数据）、`VideoShots[]`（视频分镜，StartTime/EndTime 单位毫秒 + Text）、`AsrSentences[]`（语音/字幕时间轴）。
- 组织与扩展：`CategoryUuid`、`Tags[]`、`Extend1~3`（自定义扩展字段，可用于后续过滤）。
- `DisableHandleMultimodalMedia`：控制当前记录多模态数据是否落索引库。

> **注意**：`DisableHandleMultimodalMedia` 的默认值描述不一致——AddDatasetDocument 文档称默认 `true`，GetDataset 返回的 `DocumentHandleConfig` 中称默认 `false`。对多模态索引有明确需求时请显式传值，勿依赖默认行为。另 `MultimodalIndexName` 与 `Metadata.Text` 已标注废弃，不要在新代码中使用。

### 文档状态（Status）

> **注意**：两份文档的状态枚举不一致。[ListDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-listdatasetdocuments-ceeb17246b42816b.md) 定义为：1=创建完成、2=文本索引构建完成、3=多模态索引构建完成、100=全量构建完成、0=失败；而 GetDatasetDocument 简化为 100=成功、0=失败、1=索引或排队中。建议以 ListDatasetDocuments 的细粒度枚举为准，判断"可用"统一使用 `Status == 100`。

## 使用方式

### 典型流程

1. `CreateDataset` 创建数据集（选择 CustomSemanticSearch 或 ThirdSearch）。
2. `AddDatasetDocument` 批量写入文档，轮询 `GetDatasetDocument` 直至 `Status = 100`。
3. `SearchDatasetDocuments` 传入 `Query` 进行召回，供妙搜/妙笔或自有应用消费。
4. 运维阶段用 `ListDatasets`（`IncludeConfig=true` 可返回配额用量）、`UpdateDataset`、`DeleteDataset` 管理。

### 搜索接口要点

[SearchDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-searchdatasetdocuments-a4c30deb56fbfd19.md) 关键参数：

- `Query`（必填）+ `DatasetId`/`DatasetName` 二选一。
- `IncludeContent`：是否返回正文，默认 false（减少响应体积）。
- 过滤条件：`CategoryUuids`、`Tags`、`DocTypes`、`DocUuids`/`DocIds`、`Extend1~3`、`CreateTimeStart/End`、`StartTime/EndTime`。
- `SearchMode`：影响返回形态——document 模式返回文档级结果并附 `ChunkInfos[]`（相关片段及其 Score）；chunk 模式直接返回 `Chunk` 片段。
- 返回结果携带 `Score`（相关性分值）、`SearchSourceType`、`SearchSource`、`SearchSourceName`，便于区分自建索引与三方信源命中。

### 列表查询与深分页

`ListDatasetDocuments` 支持按 Status、DocType、类目、标签、扩展字段、创建时间等组合筛选，`IncludeFields` 可选返回 `content`、`chunks`。**查询第 10000 条以上数据时必须传 `NextToken`**（从上一页响应获取），常规 `PageNumber` 翻页无法覆盖深分页场景。

### 响应结构约定

所有接口返回统一外层结构：`RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode`。业务失败时 `Success=false`，错误码详见阿里云 AiMiaoBi 错误中心。

## 限制和注意事项

- **配额限制**：`ListDatasets` 返回的用量信息显示，自建语义索引场景有文档总量配额（示例 `DocQuota=1000`）与数据集数量配额（示例 3 个）；三方搜索场景数据集配额示例为 2 个。实际配额以账号返回为准，接近上限时应提前清理或申请扩容。
- **命名唯一性**：`DatasetName` 全局唯一，创建前建议先 `ListDatasets` 校验。
- **删除操作**：`DeleteDataset` 的 `DatasetId` 为必填（long 类型）；`DeleteDatasetDocument` 支持 `DocId`/`DocUuid` 定位，返回被删除文档标识数组。删除不可逆，调用前确认引用关系。
- **UpdateDatasetDocument 仅更新元信息**：可改 Title、Tags、CategoryUuid、Extend1~3 等，不支持修改正文内容；正文变更需删除后重新添加。
- **超时配置**：三方搜索 API 的 `ConnectTimeout`/`SocketTimeout` 单位为毫秒（示例 3000），设置过短会导致召回失败。
- **权限**：所有 Action 均为全部资源级别授权，无法按数据集做细粒度 RAM 隔离；多租户隔离需在业务层通过 `AccessLevel`（如 private）与管理员机制实现。

## 来源文档

- [妙搜-数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-dat-b6fd099985e274e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-search-data-source)
- [CreateDataset](../../raw/_short/api-aimiaobi-2023-08-01-createdataset-1f6c6af171e2174b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createdataset)
- [GetDataset](../../raw/_short/api-aimiaobi-2023-08-01-getdataset-22149b3781cffd5d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdataset)
- [UpdateDataset](../../raw/_short/api-aimiaobi-2023-08-01-updatedataset-84bb97dbcac8c8eb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatedataset)
- [ListDatasets](../../raw/_short/api-aimiaobi-2023-08-01-listdatasets-0f50aee17fb84ace.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatasets)
- [AddDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-adddatasetdocument-9b751b0f9ec6b91e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-adddatasetdocument)
- [DeleteDataset - 数据源-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletedataset-0ec7388963806422.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedataset)
- [GetDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-getdatasetdocument-53e494d1732896c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdatasetdocument)
- [ListDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-listdatasetdocuments-ceeb17246b42816b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatasetdocuments)
- [UpdateDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-updatedatasetdocument-20a215b97bba17aa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatedatasetdocument)
- [SearchDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-searchdatasetdocuments-a4c30deb56fbfd19.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-searchdatasetdocuments)
- [DeleteDatasetDocument - 数据源-删除数据集文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedatasetdocument-c2d21ec292e79729.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedatasetdocument)


