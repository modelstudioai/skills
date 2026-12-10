# agent development api aimiaobi 2023 08 01 dir wonderful search data source

本页汇总 AiMiaoBi（2023-08-01）「妙搜-数据源」目录下的全部 OpenAPI，用于在百炼业务空间内以编程方式管理妙搜/妙笔的数据源（Dataset）及其文档（Document）。接口分为两组：数据源的增删改查（CreateDataset / GetDataset / UpdateDataset / ListDatasets / DeleteDataset）与数据源文档的增删改查及检索（AddDatasetDocument / GetDatasetDocument / UpdateDatasetDocument / ListDatasetDocuments / SearchDatasetDocuments / DeleteDatasetDocument）。完整接口目录见 [妙搜-数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-dat-b6fd099985e274e6.md)。

## 接口总览

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| CreateDataset | 创建数据源 | `aimiaobi:CreateDataset` | create |
| GetDataset | 查询数据源详情 | `aimiaobi:GetDataset` | get |
| UpdateDataset | 更新数据源配置 | `aimiaobi:UpdateDataset` | update |
| ListDatasets | 分页查询数据源、返回配额 | `aimiaobi:ListDatasets` | list |
| DeleteDataset | 删除数据源 | `aimiaobi:DeleteDataset` | delete |
| AddDatasetDocument | 写入文档 | `aimiaobi:AddDatasetDocument` | create |
| GetDatasetDocument | 查询单篇文档 | `aimiaobi:GetDatasetDocument` | get |
| UpdateDatasetDocument | 修改文档标题/标签/类目/扩展字段 | `aimiaobi:UpdateDatasetDocument` | update |
| ListDatasetDocuments | 按条件分页列举文档 | `aimiaobi:ListDatasetDocuments` | list |
| SearchDatasetDocuments | 语义/关键词检索文档 | `aimiaobi:SearchDatasetDocuments` | list |
| DeleteDatasetDocument | 删除文档 | `aimiaobi:DeleteDatasetDocument` | delete |

所有接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，无条件关键字与关联操作。

## 数据源模型与关键参数

### 数据源类型（DatasetType）

- `CustomSemanticSearch`（默认）：自建语义索引，由用户上传文档构建数据集。
- `ThirdSearch`：三方搜索源，通过配置用户自有搜索 API 接入。

### 通用参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `WorkspaceId` | string | 百炼业务空间标识（如 `llm-xxx`），除 UpdateDatasetDocument 外均标注为必填 |
| `DatasetId` / `DatasetName` | integer / string | 数据源定位方式，多数接口二选一必填；`DatasetName` 全局唯一 |
| `DatasetDescription` | string | 控制台展示名称，建议传业务可读名称 |
| `SearchDatasetEnable` | integer | 可见性开关：0 全关、1 仅妙搜、2 仅妙笔、3 妙搜&妙笔（默认） |
| `AccessLevel` | string | 开放级别，如 `private` |

创建参数详见 [CreateDataset](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-createdataset.md)。

### 三方搜索配置（DatasetConfig.SearchSourceConfigs）

每个搜索源包含：

- `DemoQuery`：用于连通性验证的关键词；`Size`：默认请求/响应条数限制（示例 10）。
- `SearchSourceRequestConfig`：`Url`、`Method`、`ConnectTimeout`/`SocketTimeout`（毫秒，示例 3000）、`Headers`、`Params`（path 参数，配合 `PathParamsEnable`）、`Body`。Header/Param 项支持 `Name`、`ValueType`（默认 string）、`ValueFormat`（`ValueType=time` 时生效）、`Value`。
- `SearchSourceResponseConfig.JqNodes`：以 jq 风格路径把第三方响应映射为标准结构，节点含 `Key`、`Type`（string / number / list / object / base）、`Path`（如 `.title`），可递归嵌套 `JqNodes`。

### 检索行为开关（DatasetConfig.SearchSourceConfig）

`TagSearchEnable`、`TagGenerateEnable`、`MetadataKeyValueSearchEnable`、`MetadataKeyValueGenerateEnable`，分别控制标签与 metadata key-value 是否参与「搜索」和「生成」，默认均为 true。

> **注意**：这 4 个开关在 [UpdateDataset](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-updatedataset.md) 中声明为 `boolean`，而 GetDataset 的返回参数中声明为 `string`（示例值 `"true"`）。解析响应时建议做兼容处理。

## 文档模型

写入文档通过 `Document` 对象（必填），核心字段：

- 标识：`DocUuid`（系统生成，不建议传入）、`DocId`（业务侧唯一 ID，推荐自行维护以便幂等更新/删除）。
- 内容：`Title`、`Content`、`Summary`、`Url`（需公网可访问）、`PubTime`（`yyyy-MM-dd HH:mm:ss`）、`SourceFrom`。
- `DocType` 决定必填字段：
  - `plainText` / `richText`（HTML）：`Content` 必填；
  - `text` / `pdf` / `word` / `image` / `video`：`Url` 必填；图片支持 gif/png/jpg/jpeg 等，视频支持 MP4/AVI/WMV/MOV 等常见格式。
- 多模态：`MultimodalMedias[]`（`MediaType`=image/video、`FileUrl`、`MediaId` 自动生成）仅用于富文本等文档内嵌的图片/视频；文档本身即多模态时该字段留空，用 `DocType` + `Url` 指定。
- 元数据：`Metadata.KeyValues[]`（key-value）、`Metadata.VideoShots[]`（分镜，`StartTime`/`EndTime` 毫秒 + `Text`）、`Metadata.AsrSentences[]`（语音/字幕，毫秒时间轴）。
- 组织与扩展：`CategoryUuid`、`Tags[]`、`Extend1`~`Extend3`。

字段定义见 [AddDatasetDocument](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-adddatasetdocument.md)。

### 索引状态（Status）

ListDatasetDocuments 给出完整枚举：`1` 创建完成、`2` 文本索引构建完成、`3` 多模态索引构建完成、`100` 全量构建完成、`0` 失败。写入后需轮询状态到 `100` 才能保证全量可召回。

> **注意**：[GetDatasetDocument](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-getdatasetdocument.md) 仅描述 `100 成功 / 0 失败 / 1 索引或排队中`，与 ListDatasetDocuments 的 1/2/3 分级不一致。建议以 ListDatasetDocuments 的枚举为准，并把非 100、非 0 的值统一视为「处理中」。

## 使用方式

1. 所有接口均为 `POST`（RPC 风格），可在 OpenAPI Explorer 中直接调试并生成 SDK 示例，免去手工签名。
2. 先取得 `WorkspaceId`，再调用 CreateDataset 创建数据源；`ThirdSearch` 类型需同时提交 `SearchSourceConfigs` 并用 `DemoQuery` 验证可用性。
3. `CustomSemanticSearch` 类型调用 AddDatasetDocument 批量写入，用 `DocId` 做业务主键；通过 GetDatasetDocument / ListDatasetDocuments 轮询 `Status`。
4. 检索使用 SearchDatasetDocuments，`Query` 必填，`DatasetId`/`DatasetName` 二选一。
5. 更新元信息用 UpdateDatasetDocument（仅支持 Title、Tags、CategoryUuid、Extend1~3 等，不改正文）；删除用 DeleteDatasetDocument（按 `DocId` 或 `DocUuid`，返回被删除文档标识数组）。

### 列举与检索的差异

- ListDatasetDocuments：面向管理，支持 `Status`、`DocType`、`CategoryUuids`、`Tags`、`Extend1~3`、`CreateTimeStart/End`、`StartTime/EndTime`、`DocUuids`、`DocIds`、`Title` 等过滤；`IncludeFields`（`content`、`chunks`）/`ExcludeFields`（`content`）控制返回体大小；分页用 `PageNumber`/`PageSize`（默认 10）。
- SearchDatasetDocuments：面向召回，返回 `Score`、`SearchSourceType`、`SearchSource`、`SearchSourceName`；`IncludeContent` 默认 false；`SearchMode` 决定返回形态——document 模式返回 `ChunkInfos[]`（文章维度相关片段及其 Score），chunk 模式返回单个 `Chunk`。参数与返回结构见 [SearchDatasetDocuments](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/ai-quan-miao-development-document/amb-api-reference/api-aimiaobi-2023-08-01-searchdatasetdocuments.md)。

### 统一响应结构

所有接口返回 `RequestId`、`Success`、`Code`、`Message`、`HttpStatusCode`；业务数据在 `Data` 中。注意 `Code` 示例值为 `NoData` 而 `Message` 为 `success`，判断成败请以 `Success` 为准。错误码统一查阅 AiMiaoBi 2023-08-01 错误中心。

## 限制与配额

ListDatasets 在 `IncludeConfig=true` 时返回配额信息（默认不返回配置与用量）：

| 场景 | 字段 | 示例值 |
| --- | --- | --- |
| 上传文件作数据源（CustomSemanticSearch） | `DocQuota` / `DocUsedQuota` | 1000 / 1 |
| 同上 | `DatasetQuota` / `DatasetUsedQuota` | 3 / 1 |
| API 引入数据源（ThirdSearch） | `DatasetQuota` / `DatasetUsedQuota` | 2 / 1 |

单个数据源的已上传文档数见列表项的 `DocUsedQuota`；`Administrators` 返回管理员 `Username`/`UserId`。以上均为示例值，实际配额以业务空间返回为准。

其他限制：

- `DatasetName` 全局唯一，命名需带业务前缀避免冲突。
- ListDatasetDocuments 查询第 10000 条以上数据时必须传 `NextToken`，深分页请改用游标方式。
- `Url`、`MultimodalMedias.FileUrl` 必须公网可访问，否则解析入库会失败（`Status=0`）。
- DeleteDataset 的 `DatasetId` 为必填（long），不支持按名称删除；DeleteDatasetDocument 则支持 `DatasetId`/`DatasetName` 二选一。

## 注意事项与文档不一致点

> **注意**：`DisableHandleMultimodalMedia` 的默认值在不同文档中相反——AddDatasetDocument 描述为「默认 true」（即默认不落多模态索引），而 GetDataset 的 `DocumentHandleConfig.DisableHandleMultimodalMedia` 描述为「默认为 false」。需要多模态召回时，请在数据源与文档两级都显式传 `false`，不要依赖默认值。

> **注意**：UpdateDataset 的返回参数与示例中出现 `NewsArticleResults`（文章列表、分页字段），与「更新数据源」的语义不符，疑为文档模板复用残留。实现时应以 `Success` 判断结果，必要时用 GetDataset 回读确认配置已生效。

> **注意**：超时字段单位以请求侧为准（毫秒，示例 3000）；GetDataset 返回示例中的 `ConnectTimeout: 30`、`SocketTimeout: 78` 只是占位示例值，不代表单位变化。

> **注意**：以下字段已废弃，勿在新代码中使用：AddDatasetDocument 的 `MultimodalIndexName`（标注「废弃：不可用」）、`Metadata.Text`（废弃字段）、ListDatasetDocuments 的 `DatasetDescription`（废弃）。GetDatasetDocument 返回中的 `Metadata.Text` 仍可能出现，属历史数据兼容。

> **注意**：UpdateDatasetDocument 将 `WorkspaceId` 标为非必填，与其他接口不一致；实践中建议始终传入，避免跨业务空间定位歧义。

## 来源文档

- [妙搜-数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-dat-b6fd099985e274e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-search-data-source)
- [CreateDataset](../../raw/_short/api-aimiaobi-2023-08-01-createdataset-1f6c6af171e2174b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createdataset)
- [GetDataset](../../raw/_short/api-aimiaobi-2023-08-01-getdataset-22149b3781cffd5d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdataset)
- [UpdateDataset](../../raw/_short/api-aimiaobi-2023-08-01-updatedataset-84bb97dbcac8c8eb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatedataset)
- [ListDatasets](../../raw/_short/api-aimiaobi-2023-08-01-listdatasets-0f50aee17fb84ace.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatasets)
- [DeleteDataset - 数据源-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletedataset-0ec7388963806422.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedataset)
- [AddDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-adddatasetdocument-9b751b0f9ec6b91e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-adddatasetdocument)
- [GetDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-getdatasetdocument-53e494d1732896c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdatasetdocument)
- [UpdateDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-updatedatasetdocument-20a215b97bba17aa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatedatasetdocument)
- [ListDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-listdatasetdocuments-ceeb17246b42816b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatasetdocuments)
- [SearchDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-searchdatasetdocuments-a4c30deb56fbfd19.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-searchdatasetdocuments)
- [DeleteDatasetDocument - 数据源-删除数据集文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedatasetdocument-c2d21ec292e79729.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedatasetdocument)


