# agent development api aimiaobi 2023 08 01 dir wonderful search data source

本文档汇总了阿里云百炼平台“妙搜”（Wonderful Search）数据源管理的 API 接口，涵盖数据集的创建、查询、更新、删除以及文档内容的增删改查与搜索功能。开发者可通过这些接口构建自定义语义索引或接入第三方搜索源，实现 Agent 应用中的知识检索与数据管理。所有接口均基于 `AiMiaoBi/2023-08-01` 版本，需配合有效的 `WorkspaceId` 进行调用。

## 核心功能与接口概览

妙搜数据源模块主要提供两类能力：**数据集管理**和**文档内容管理**。

### 1. 数据集管理 (Dataset Management)
用于定义搜索的数据边界和配置来源。支持两种类型：
*   **CustomSemanticSearch**：自建语义索引，用户上传文档构建知识库。
*   **ThirdSearch**：三方搜索源，通过配置外部 API 接入实时数据。

关键接口包括：
*   [CreateDataset](../../raw/_short/api-aimiaobi-2023-08-01-createdataset-1f6c6af171e2174b.md)：创建数据集，配置搜索开关及三方 API 参数。
*   [GetDataset](../../raw/_short/api-aimiaobi-2023-08-01-getdataset-22149b3781cffd5d.md)：获取数据集详情，包括配置信息和用量。
*   [ListDatasets](../../raw/_short/api-aimiaobi-2023-08-01-listdatasets-0f50aee17fb84ace.md)：分页查询数据集列表，支持按时间、名称过滤。
*   [UpdateDataset](../../raw/_short/api-aimiaobi-2023-08-01-updatedataset-84bb97dbcac8c8eb.md)：更新数据集描述、搜索可见性或三方 API 配置。
*   [DeleteDataset](../../raw/_short/api-aimiaobi-2023-08-01-deletedataset-0ec7388963806422.md)：删除指定数据集及其关联索引。

### 2. 文档内容管理 (Document Management)
针对 `CustomSemanticSearch` 类型数据集，管理具体的文档条目。

关键接口包括：
*   [AddDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-adddatasetdocument-9b751b0f9ec6b91e.md)：添加文档，支持纯文本、富文本、PDF、Word、图片及视频等多模态格式。
*   [SearchDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-searchdatasetdocuments-a4c30deb56fbfd19.md)：执行语义搜索，返回相关文档片段及评分。
*   [ListDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-listdatasetdocuments-ceeb17246b42816b.md)：列出数据集内的文档，支持状态、类型、标签等过滤。
*   [GetDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-getdatasetdocument-53e494d1732896c8.md)：获取单个文档的详细元数据和内容。
*   [UpdateDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-updatedatasetdocument-20a215b97bba17aa.md)：修改文档标题、标签、扩展字段等元信息。
*   [DeleteDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-deletedatasetdocument-c2d21ec292e79729.md)：从数据集中移除特定文档。

## 关键参数说明

### 通用必填参数
*   **WorkspaceId** (`string`, 必填): 阿里云百炼业务空间唯一标识。所有接口均需传入此参数以定位资源归属。

### 数据集配置参数 (CreateDataset / UpdateDataset)
*   **DatasetType** (`string`): 
    *   `CustomSemanticSearch`: 默认值，适用于上传本地文档构建索引。
    *   `ThirdSearch`: 适用于对接外部搜索 API。
*   **SearchDatasetEnable** (`integer`): 控制数据集在哪些产品中可见。
    *   `0`: 全部关闭
    *   `1`: 仅妙搜可见
    *   `2`: 仅妙笔可见
    *   `3`: 妙搜 & 妙笔均可见 (默认)
*   **DatasetConfig**: 当类型为 `ThirdSearch` 时，需在此对象中配置 `SearchSourceConfigs`，包含 API 地址 (`Url`)、请求方法 (`Method`)、超时设置 (`ConnectTimeout`, `SocketTimeout`) 以及响应解析规则 (`JqNodes`)。

### 文档添加参数 (AddDatasetDocument)
*   **DocType** (`string`): 决定内容解析方式。
    *   `plainText` / `richText`: 需提供 `Content`。
    *   `text` / `pdf` / `word` / `image` / `video`: 需提供公网可访问的 `Url`。
*   **MultimodalMedias**: 若文档内嵌图片或视频且需单独索引，可通过此数组传入多模态数据 URL 及类型。
*   **Metadata**: 支持 `KeyValues` 数组，用于存储自定义键值对，可在搜索时作为过滤条件或返回结果的一部分。

## 使用方式与最佳实践

### 1. 权限配置
调用前需在 RAM 控制台为当前用户或角色授予相应的 Action 权限。例如，创建数据集需要 `aimiaobi:CreateDataset` 权限，搜索文档需要 `aimiaobi:SearchDatasetDocuments` 权限。所有操作均支持“全部资源”授权。

### 2. 文档索引状态监控
添加文档后，系统会异步构建索引。开发者应通过 [ListDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-listdatasetdocuments-ceeb17246b42816b.md) 或 [GetDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-getdatasetdocument-53e494d1732896c8.md) 轮询 `Status` 字段：
*   `1`: 创建完成
*   `2`: 文本索引构建完成
*   `3`: 多模态索引构建完成
*   `100`: 全量构建完成（可搜索）
*   `0`: 失败

建议在 `Status=100` 后再执行搜索操作，以确保召回率。

### 3. 搜索模式选择
[SearchDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-searchdatasetdocuments-a4c30deb56fbfd19.md) 接口支持 `SearchMode` 参数（虽未在基础参数表中详细展开枚举值，但通常分为 document 模式和 chunk 模式）。
*   **Document 模式**: 返回完整文档信息及相关的 `ChunkInfos` 列表，适合需要上下文理解的场景。
*   **Chunk 模式**: 直接返回匹配的片段 (`Chunk`)，适合 RAG 应用中快速提取答案依据的场景。

## 限制与注意事项

> **注意**：关于 `MultimodalIndexName` 字段，在 [AddDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-adddatasetdocument-9b751b0f9ec6b91e.md) 文档中标记为“废弃：不可用”。请勿在代码中使用该字段，多模态索引行为由 `DisableHandleMultimodalMedia` 布尔值控制（默认为 false，即启用多模态处理；设为 true 则禁用）。

> **注意**：`DatasetName` 全局唯一。在创建数据集时，如果名称冲突会导致失败。建议采用 `{业务域}-{用途}-{版本号}` 的命名规范以避免冲突。

> **注意**：对于 `ThirdSearch` 类型的数据集，配置的 API 必须保证公网可访问且响应格式符合 `JqNodes` 定义的 JSON Path 解析规则。若 API 响应结构变更，需同步更新 `UpdateDataset` 中的配置，否则搜索将返回空结果或报错。

> **注意**：分页查询超过 10,000 条数据时，[ListDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-listdatasetdocuments-ceeb17246b42816b.md) 接口要求传入 `NextToken` 而非传统的 `PageNumber`，请确保正确处理游标分页逻辑。

## 来源文档

- [妙搜-数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-dat-b6fd099985e274e6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-search-data-source)
- [CreateDataset](../../raw/_short/api-aimiaobi-2023-08-01-createdataset-1f6c6af171e2174b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createdataset)
- [GetDataset](../../raw/_short/api-aimiaobi-2023-08-01-getdataset-22149b3781cffd5d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdataset)
- [ListDatasets](../../raw/_short/api-aimiaobi-2023-08-01-listdatasets-0f50aee17fb84ace.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatasets)
- [UpdateDataset](../../raw/_short/api-aimiaobi-2023-08-01-updatedataset-84bb97dbcac8c8eb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatedataset)
- [DeleteDataset - 数据源-删除](../../raw/_short/api-aimiaobi-2023-08-01-deletedataset-0ec7388963806422.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedataset)
- [AddDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-adddatasetdocument-9b751b0f9ec6b91e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-adddatasetdocument)
- [GetDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-getdatasetdocument-53e494d1732896c8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdatasetdocument)
- [UpdateDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-updatedatasetdocument-20a215b97bba17aa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatedatasetdocument)
- [ListDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-listdatasetdocuments-ceeb17246b42816b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdatasetdocuments)
- [DeleteDatasetDocument - 数据源-删除数据集文档](../../raw/_short/api-aimiaobi-2023-08-01-deletedatasetdocument-c2d21ec292e79729.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletedatasetdocument)
- [SearchDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-searchdatasetdocuments-a4c30deb56fbfd19.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-searchdatasetdocuments)


