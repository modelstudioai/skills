# agent development api aimiaobi 2023 08 01 dir wonderful search data source

妙搜数据源 API（AiMiaoBi `2023-08-01`）提供数据集（Dataset）与数据集文档（DatasetDocument）的全生命周期管理能力，是百炼全妙解决方案中"妙搜/妙笔"检索增强场景的数据底座。开发者可通过这组接口创建自建语义索引或接入三方搜索 API，上传文本、PDF、Word、图片、视频等多模态文档，并执行语义检索。完整接口清单见 [妙搜-数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-dat-b6fd099985e274e6.md)。

## 接口总览

所有接口均为 `POST` 请求，可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。RAM 授权 Action 前缀统一为 `aimiaobi:`，资源类型为全部资源（不支持资源级授权）。

### 数据集管理

| 接口 | 功能 | RAM Action |
| --- | --- | --- |
| CreateDataset | 创建数据集 | `aimiaobi:CreateDataset` |
| GetDataset | 查询数据集详情 | `aimiaobi:GetDataset` |
| UpdateDataset | 更新数据集配置 | `aimiaobi:UpdateDataset` |
| ListDatasets | 分页查询数据集列表及配额 | `aimiaobi:ListDatasets` |
| DeleteDataset | 删除数据集 | `aimiaobi:DeleteDataset` |

### 文档管理

| 接口 | 功能 | RAM Action |
| --- | --- | --- |
| AddDatasetDocument | 添加文档到数据集 | `aimiaobi:AddDatasetDocument` |
| GetDatasetDocument | 获取单篇文档详情 | `aimiaobi:GetDatasetDocument` |
| UpdateDatasetDocument | 修改文档元信息 | `aimiaobi:UpdateDatasetDocument` |
| ListDatasetDocuments | 按条件分页查询文档列表 | `aimiaobi:ListDatasetDocuments` |
| SearchDatasetDocuments | 语义搜索文档 | `aimiaobi:SearchDatasetDocuments` |
| DeleteDatasetDocument | 删除文档 | `aimiaobi:DeleteDatasetDocument` |

## 数据集类型与关键参数

### DatasetType（数据集类型）

在 [CreateDataset](../../raw/_short/api-aimiaobi-2023-08-01-createdataset-1f6c6af171e2174b.md) 中通过 `DatasetType` 指定：

- **`CustomSemanticSearch`**（默认）：自建语义索引，用户上传文档构建数据集。
- **`ThirdSearch`**：三方搜索源，配置用户自己的搜索 API，通过 `DatasetConfig.SearchSourceConfigs` 定义请求/响应映射。

### 通用必填参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，形如 `llm-xxx`。
- `DatasetName`（string）：数据集名称，**全局唯一**；多数接口支持 `DatasetId` 与 `DatasetName` 二选一定位数据集。

### SearchDatasetEnable（可见性开关）

控制数据集对上层产品的可见范围：

| 值 | 含义 |
| --- | --- |
| 0 | 全部关闭 |
| 1 | 仅妙搜可见 |
| 2 | 仅妙笔可见 |
| 3 | 妙搜 & 妙笔均可见（默认） |

### 三方搜索源配置（ThirdSearch）

`SearchSourceConfigs` 数组中每个元素包含：

- `SearchSourceRequestConfig`：`Url`、`Method`、`ConnectTimeout` / `SocketTimeout`（毫秒）、`Headers`、`Params`（path 参数，需 `PathParamsEnable=true`）、`Body`。
- `SearchSourceResponseConfig.JqNodes`：以 jq 风格路径（如 `.title`）将三方 API 响应映射为标准字段，节点类型支持 `string / number / list / object / base`，可嵌套子节点。
- `DemoQuery`：用于验证 API 可用性的测试关键词；`Size`：默认请求/响应条数限制。

### 检索行为配置（SearchSourceConfig）

以下开关默认均为 `true`，控制标签和 metadata 是否参与搜索/生成：

- `TagSearchEnable` / `TagGenerateEnable`
- `MetadataKeyValueSearchEnable` / `MetadataKeyValueGenerateEnable`

> **注意**：`SearchSourceConfig` 各开关字段在 [GetDataset](../../raw/_short/api-aimiaobi-2023-08-01-getdataset-22149b3781cffd5d.md) 返回参数中标注为 string 类型（示例值 `"true"`），而在 [UpdateDataset](../../raw/_short/api-aimiaobi-2023-08-01-updatedataset-84bb97dbcac8c8eb.md) 请求参数中为 boolean 类型。序列化时请以实际接口调试结果为准。

## 文档管理

### 支持的文档类型（DocType）

[AddDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-adddatasetdocument-9b751b0f9ec6b91e.md) 支持以下类型：

| DocType | 说明 | 必选字段 |
| --- | --- | --- |
| `plainText` | 纯文本 | `Content` |
| `richText` | 富文本（HTML） | `Content` |
| `text` | 文本文件 | `Url` |
| `pdf` / `word` | 文档文件 | `Url` |
| `image` | 图片（gif、png、jpg、jpeg 等常见格式） | `Url` |
| `video` | 视频（MP4、AVI、WMV、MOV 等常见格式） | `Url` |

`Url` 必须为公网可访问地址。文档本身为多模态数据时通过 `DocType + Url` 指定；富文本内嵌的图片/视频通过 `MultimodalMedias` 数组传入（`MediaType` 取 `image` / `video`）。视频还可携带 `Metadata.VideoShots`（分镜）和 `Metadata.AsrSentences`（语音/字幕），时间单位均为毫秒。

其他实用字段：`DocId`（业务侧自定义唯一 ID）、`Tags`、`CategoryUuid`、`Extend1~3`（自定义扩展字段）、`Metadata.KeyValues`（key-value 结构元数据）。

> **注意**：`MultimodalIndexName` 与 `Metadata.Text` 已标注废弃，请勿使用。另外 `DisableHandleMultimodalMedia` 的默认值在不同文档中描述不一致：AddDatasetDocument 中标注"默认 true"，而 GetDataset 的 `DocumentHandleConfig.DisableHandleMultimodalMedia` 标注"默认为 false"，建议显式传值以避免歧义。

### 文档索引状态（Status）

[ListDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-listdatasetdocuments-ceeb17246b42816b.md) 给出的完整状态枚举：

- `1`：创建完成
- `2`：文本索引构建完成
- `3`：多模态索引构建完成
- `100`：全量构建完成
- `0`：失败

> **注意**：GetDatasetDocument 中的 Status 描述为简化版（"1：索引或排队中"），与 ListDatasetDocuments 的枚举定义不一致，应以 ListDatasetDocuments 的分阶段状态为准。文档上传后索引异步构建，检索前建议轮询确认 `Status=100`。

### 分页与深翻页

ListDatasetDocuments 支持 `PageNumber` / `PageSize`（默认 10）分页，并可按 `Status`、`DocType`、`Tags`、`CategoryUuids`、`CreateTimeStart/End`、`DocUuids`、`DocIds` 等条件过滤。**查询第 10000 条以上数据时必须传 `NextToken`**。可通过 `IncludeFields`（如 `content`、`chunks`）和 `ExcludeFields` 控制返回体大小。

## 语义搜索

[SearchDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-searchdatasetdocuments-a4c30deb56fbfd19.md) 是核心检索接口：

- 必填：`WorkspaceId`、`Query`（搜索内容），以及 `DatasetId` / `DatasetName` 二选一。
- `IncludeContent`：是否返回正文，默认 `false`。
- `SearchMode`：搜索模式；返回结果区分 document 模式（`ChunkInfos` 返回文章维度相关片段列表）与 chunk 模式（直接返回 `Chunk` 片段）。
- 过滤条件：`Tags`、`CategoryUuids`、`DocTypes`、`DocUuids`、`DocIds`、`Extend1~3`、时间范围等。
- 返回字段含相关性 `Score`、来源信息（`SearchSourceType` / `SearchSource` / `SearchSourceName`）及文档元数据。

典型调用流程：

```text
CreateDataset → AddDatasetDocument → 轮询 Status=100 → SearchDatasetDocuments
```

## 配额与限制

ListDatasets 设置 `IncludeConfig=true` 时返回配额信息（默认不返回）：

- `CustomSemanticSearchConfig`：`DocQuota`（总文档配额，示例 1000）、`DocUsedQuota`、`DatasetQuota`（数据集数量配额，示例 3）、`DatasetUsedQuota`。
- `ThirdSearchConfig`：`DatasetQuota`（示例 2）、`DatasetUsedQuota`。

以上示例值仅供参考，实际配额以账号返回为准。

## 注意事项

- **定位参数二选一**：GetDataset、ListDatasetDocuments、SearchDatasetDocuments、DeleteDatasetDocument 均要求 `DatasetId` 与 `DatasetName` 至少传一个；DeleteDataset 则强制要求 `DatasetId`。
- **UpdateDatasetDocument 仅更新元信息**：可修改 `Title`、`Tags`、`CategoryUuid`、`Extend1~3` 等字段，不支持修改正文内容；如需更新内容请删除后重新添加。
- **UpdateDatasetDocument 的 WorkspaceId 标注为"否"（非必填）**，与其他接口不一致，实践中建议始终传入。
- **ID 体系区分**：`DocUuid` 为系统自动生成（不建议手动传入），`DocId` 为业务侧自定义 ID，两者均可用于查询和删除。
- **错误处理**：响应统一包含 `RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode`；错误码详见 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- 部分接口文档存在截断（如 CreateDataset 响应参数、AddDatasetDocument 的 Tags 之后字段），完整定义请以 OpenAPI Explorer 在线调试为准。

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


