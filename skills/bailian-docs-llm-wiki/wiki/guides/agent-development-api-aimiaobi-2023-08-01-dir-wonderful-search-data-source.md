# agent development api aimiaobi 2023 08 01 dir wonderful search data source

本文档介绍了阿里云百炼平台中“妙搜”（Wonderful Search）数据源管理的 API 接口体系，涵盖数据集的创建、配置、文档管理及检索功能。开发者可通过这些接口构建自建语义索引或接入第三方搜索源，实现灵活的知识库管理与智能搜索能力。核心功能包括数据集生命周期管理、多模态文档处理及基于配置的搜索召回。

## 支持的功能与模型类型

妙搜数据源主要支持两种类型的搜索场景，通过 `DatasetType` 参数进行区分：

1.  **CustomSemanticSearch**（默认）：自建语义索引。用户上传文档（文本、图片、视频等），系统自动构建向量索引，支持语义搜索。
2.  **ThirdSearch**：三方搜索源。用户配置外部搜索 API，系统将请求转发至第三方服务并解析返回结果。

在 [CreateDataset](../../raw/_short/api-aimiaobi-2023-08-01-createdataset-1f6c6af171e2174b.md) 接口中，可以通过 `DatasetConfig` 对象详细定义这两种类型的行为。对于 `ThirdSearch`，需配置 `SearchSourceConfigs`，包括 API 地址、请求方法、超时时间及响应解析规则（JqNodes）。

## 关键参数说明

### 数据集管理参数

*   **WorkspaceId** (string, 必填): 阿里云百炼业务空间唯一标识。所有接口均需传入此参数以定位资源所属空间。
*   **DatasetName** (string): 数据集名称，全局唯一。在查询和更新操作中，通常与 `DatasetId` 二选一使用。
*   **SearchDatasetEnable** (integer): 控制数据集在不同产品中的可见性。
    *   `0`: 全部关闭
    *   `1`: 仅妙搜可见
    *   `2`: 仅妙笔可见
    *   `3`: 妙搜 & 妙笔均可见（默认）

### 文档添加参数 (AddDatasetDocument)

向数据集中添加文档时，[AddDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-adddatasetdocument-9b751b0f9ec6b91e.md) 接口支持丰富的元数据字段：

*   **DocType**: 指定文档类型，如 `plainText`, `richText`, `pdf`, `word`, `image`, `video`。不同对应对 `Content` 或 `Url` 字段的必选要求。
*   **MultimodalMedias**: 用于传入文档内嵌的多模态数据（图片、视频），以便在搜索结果中召回对应媒体文件。
*   **Metadata**: 支持自定义键值对 (`KeyValues`)、标签 (`Tags`) 及类目 (`CategoryUuid`)，用于后续的过滤搜索。
*   **VideoShots / AsrSentences**: 针对视频文档，可传入分镜信息和语音识别结果，提升视频内容的可搜索性。

### 搜索参数 (SearchDatasetDocuments)

执行搜索时，[SearchDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-searchdatasetdocuments-a4c30deb56fbfd19.md) 接口允许精细控制返回结果：

*   **Query**: 搜索关键词或自然语言问题。
*   **IncludeContent**: 布尔值，控制是否返回文档正文内容，默认为 `false` 以减少数据传输量。
*   **Filters**: 支持通过 `CategoryUuids`, `Tags`, `Extend1-3`, `CreateTimeStart/End` 等字段进行结构化过滤。
*   **SearchMode**: 可选参数，可能影响搜索算法策略（具体取值需参考最新控制台或 SDK 定义）。

## 使用方式与流程

典型的开发流程如下：

1.  **创建数据集**: 调用 `CreateDataset`，指定 `DatasetType` 和基础配置。若为 `ThirdSearch`，需在此步完成 API 连通性验证（通过 `DemoQuery`）。
2.  **上传文档**: 调用 `AddDatasetDocument` 批量或单个添加文档。注意监控文档状态，异步索引构建可能需要时间。
3.  **查询状态**: 使用 `GetDatasetDocument` 或 `ListDatasetDocuments` 检查文档的 `Status` 字段。
    *   `100`: 全量构建完成，可正常搜索。
    *   `1`: 索引或排队中。
    *   `0`: 失败。
4.  **执行搜索**: 调用 `SearchDatasetDocuments` 获取相关文档片段或全文。
5.  **维护数据**: 使用 `UpdateDataset` 修改配置，`DeleteDataset` 删除整个数据集，或 `DeleteDatasetDocument` 删除特定文档。

> **注意**：在 [GetDataset](../../raw/_short/api-aimiaobi-2023-08-01-getdataset-22149b3781cffd5d.md) 接口的返回示例中，`ConnectTimeout` 和 `SocketTimeout` 的单位描述存在不一致。在 `CreateDataset` 文档中明确单位为毫秒（ms），但在 `GetDataset` 的 JSON 示例中数值较小（如 30, 78），这可能暗示实际存储单位或默认值差异。建议开发者在配置第三方搜索源时，显式设置合理的超时时间（如 3000ms），并以实际测试为准。

## 限制与注意事项

1.  **配额限制**: 每个 Workspace 下的数据集数量和文档数量存在配额限制。可通过 `ListDatasets` 接口返回的 `CustomSemanticSearchConfig` 和 `ThirdSearchConfig` 查看当前已用配额和总配额。
2.  **分页机制**: `ListDatasetDocuments` 和 `SearchDatasetDocuments` 支持分页。当查询第 10000 条以上数据时，必须使用 `NextToken` 进行游标分页，而非传统的 `PageNumber`。
3.  **废弃字段**: 
    *   `MultimodalIndexName` 在 `AddDatasetDocument` 中标记为废弃，不可用。
    *   `Metadata.Text` 字段在部分文档中被标记为废弃，建议使用 `KeyValues` 结构存储元数据。
    *   `DatasetDescription` 在 `ListDatasetDocuments` 的请求参数中标记为废弃。
4.  **权限管理**: 所有 API 调用均需具备相应的 RAM 权限（如 `aimiaobi:CreateDataset`）。建议在 RAM 策略中精确授权，避免使用过大的权限范围。
5.  **错误处理**: 所有接口返回统一的 `RequestId`, `Success`, `Code`, `Message` 结构。遇到错误时，请记录 `RequestId` 以便联系技术支持排查。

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
- [DeleteDatasetDocument - 数据源-删除数据集文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedatasetdocument-c2d21ec292e79729.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedatasetdocument)
- [SearchDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-searchdatasetdocuments-a4c30deb56fbfd19.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-searchdatasetdocuments)


