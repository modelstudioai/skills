# agent development api aimiaobi 2023 08 01 dir wonderful search data source

妙搜数据源 API（AiMiaoBi 2023-08-01）提供数据集与文档的全生命周期管理能力，支持自建语义索引和三方搜索 API 两种数据源类型。开发者可通过这组接口完成数据集的创建、查询、更新、删除，以及文档的增删改查和语义搜索，为妙搜和妙笔产品提供底层数据支撑。

## 数据源类型

系统支持两种数据集类型（`DatasetType`）：

| 类型 | 说明 |
|------|------|
| `CustomSemanticSearch` | 自建语义索引（默认），用户上传文档构建数据集 |
| `ThirdSearch` | 三方搜索源，配置用户自己的搜索 API |

通过 `SearchDatasetEnable` 控制数据集可见性：`0` 全部关闭、`1` 仅妙搜可见、`2` 仅妙笔可见、`3` 妙搜与妙笔均可见（默认）。

详见 [CreateDataset](../../raw/_short/api-aimiaobi-2023-08-01-createdataset-1f6c6af171e2174b.md) 中的参数定义。

## API 总览

所有接口均为 `POST` 方法，RAM Action 前缀为 `aimiaobi:`。完整接口列表参见 [妙搜-数据源](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-search-dat-b6fd099985e274e6.md)。

### 数据集管理

| 接口 | 功能 | 必填参数 |
|------|------|----------|
| CreateDataset | 创建数据集 | WorkspaceId, DatasetName |
| GetDataset | 获取数据集详情 | WorkspaceId + (DatasetId 或 DatasetName) |
| UpdateDataset | 更新数据集配置 | WorkspaceId, DatasetId |
| ListDatasets | 分页查询数据集列表 | WorkspaceId |
| DeleteDataset | 删除数据集 | WorkspaceId, DatasetId |

### 文档管理

| 接口 | 功能 | 必填参数 |
|------|------|----------|
| AddDatasetDocument | 添加文档 | WorkspaceId, Document 对象 |
| GetDatasetDocument | 获取单篇文档详情 | WorkspaceId + (DocUuid 或 DocId) |
| UpdateDatasetDocument | 修改文档元信息 | Document 对象 |
| ListDatasetDocuments | 分页查询文档列表 | WorkspaceId + (DatasetId 或 DatasetName) |
| SearchDatasetDocuments | 语义搜索文档 | WorkspaceId, Query + (DatasetId 或 DatasetName) |
| DeleteDatasetDocument | 删除文档 | WorkspaceId + (DatasetId 或 DatasetName) + (DocId 或 DocUuid) |

## 关键参数说明

### 公共参数

- **WorkspaceId**（string，必填）：百炼业务空间唯一标识，格式如 `llm-xxx`。
- **DatasetId / DatasetName**：多数接口中二选一必填，用于定位数据集。

### 文档类型（DocType）

在 [AddDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-adddatasetdocument-9b751b0f9ec6b91e.md) 中支持以下文档类型：

| DocType | 说明 | 必选字段 |
|---------|------|----------|
| `plainText` | 纯文本 | Content |
| `richText` | 富文本 HTML | Content |
| `text` | 文本文件 | Url |
| `pdf` | PDF 文件 | Url |
| `word` | Word 文件 | Url |
| `image` | 图片（gif/png/jpg/jpeg 等） | Url |
| `video` | 视频（MP4/AVI/WMV/MOV 等） | Url |

### 文档状态（Status）

| 值 | 含义 |
|----|------|
| 0 | 失败 |
| 1 | 创建完成 |
| 2 | 文本索引构建完成 |
| 3 | 多模态索引构建完成 |
| 100 | 全量构建完成 |

> **注意**：[GetDatasetDocument](../../raw/_short/api-aimiaobi-2023-08-01-getdatasetdocument-53e494d1732896c8.md) 返回的状态描述为"100：成功、0：失败、1：索引或排队中"，与 ListDatasetDocuments 中的细分状态（1/2/3/100）存在差异，建议以 ListDatasetDocuments 的定义为准。

### 三方搜索配置（DatasetConfig.SearchSourceConfigs）

当 `DatasetType = ThirdSearch` 时，需配置搜索 API：

```json
{
  "SearchSourceRequestConfig": {
    "Url": "https://your-search-api.com/search",
    "Method": "POST",
    "ConnectTimeout": 3000,
    "SocketTimeout": 3000,
    "Headers": [{"Name": "Authorization", "Value": "Bearer xxx"}],
    "Body": "{\"query\": \"${query}\"}"
  },
  "SearchSourceResponseConfig": {
    "JqNodes": [
      {"Key": "title", "Type": "string", "Path": ".title"},
      {"Key": "content", "Type": "string", "Path": ".content"}
    ]
  },
  "DemoQuery": "测试关键词",
  "Size": 10
}
```

响应解析使用 JQ 路径表达式，支持嵌套节点配置，节点类型包括 `string`、`number`、`list`、`object`、`base`。

### 搜索配置项（SearchSourceConfig）

控制标签和 metadata 是否参与搜索/生成：

- `TagSearchEnable`：标签参与搜索（默认 true）
- `TagGenerateEnable`：标签参与生成（默认 true）
- `MetadataKeyValueSearchEnable`：metadata key-value 参与搜索（默认 true）
- `MetadataKeyValueGenerateEnable`：metadata key-value 参与生成（默认 true）

> **注意**：GetDataset 返回这些字段类型为 string（如 `"true"`），而 UpdateDataset 请求参数中类型为 boolean。调用时请注意类型转换。

## 使用方式

### 创建数据集并添加文档

```python
# 1. 创建自建语义索引数据集
create_dataset(workspace_id="llm-xxx", dataset_name="my_kb",
               dataset_type="CustomSemanticSearch", search_dataset_enable=3)

# 2. 添加文档
add_dataset_document(workspace_id="llm-xxx", dataset_name="my_kb", document={
    "Title": "产品说明",
    "Content": "正文内容...",
    "DocType": "plainText",
    "DocId": "biz-doc-001",
    "Tags": ["产品", "说明书"],
    "PubTime": "2024-12-09 13:35:40"
})

# 3. 搜索文档
search_dataset_documents(workspace_id="llm-xxx", dataset_name="my_kb",
                         query="产品功能介绍", include_content=True, page_size="10")
```

### 搜索结果结构

[SearchDatasetDocuments](../../raw/_short/api-aimiaobi-2023-08-01-searchdatasetdocuments-a4c30deb56fbfd19.md) 返回结果包含：

- `Documents[]`：文档列表，含 Score 相关性分数
- `ChunkInfos[]`：document 模式下返回文章维度相关片段列表
- `Chunk`：chunk 模式下直接返回匹配片段
- `SearchSourceType` / `SearchSource` / `SearchSourceName`：标识数据来源

支持通过 `SearchMode` 切换搜索模式，通过 `CategoryUuids`、`Tags`、`DocTypes`、时间范围等进行过滤。

### 分页查询

ListDatasetDocuments 支持标准分页（PageNumber + PageSize），查询超过 10000 条数据时需使用 `NextToken` 进行游标翻页。

## 配额与限制

根据 [ListDatasets](../../raw/_short/api-aimiaobi-2023-08-01-listdatasets-0f50aee17fb84ace.md) 返回的配额信息：

| 资源 | 配额示例 |
|------|----------|
| CustomSemanticSearch 数据集数量 | 3 |
| CustomSemanticSearch 文档总数 | 1000 |
| ThirdSearch 数据集数量 | 2 |

设置 `IncludeConfig=true` 可在 ListDatasets 响应中获取当前用量和配额上限。

## 注意事项

1. **DatasetName 全局唯一**：创建时名称不可重复，后续可通过 Name 或 Id 定位数据集。
2. **多模态处理**：`DisableHandleMultimodalMedia` 控制是否将图片/视频落入多模态索引库。AddDatasetDocument 中默认为 `true`（不处理），如需多模态搜索能力需显式设为 `false`。
3. **废弃字段**：`MultimodalIndexName` 已废弃不可用；`Metadata.Text` 为废弃字段；ListDatasetDocuments 中的 `DatasetDescription` 参数已废弃。
4. **UpdateDatasetDocument 仅更新元信息**：该接口只能修改 Title、Tags、CategoryUuid、Extend 字段，不支持修改文档正文内容。如需更新正文，应删除后重新添加。
5. **超时配置单位**：三方搜索 API 的 ConnectTimeout 和 SocketTimeout 单位为毫秒，建议设置为 3000ms。
6. **RAM 授权**：所有接口的资源类型均为"全部资源"，不支持资源级授权，需在 RAM 策略中授予对应的 `aimiaobi:*` Action。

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


