# rag api rag api chunks

百炼平台 RAG API 提供了一套完整的切片（Chunk）管理接口，支持对知识库中的文本、表格及图片数据进行增删改查操作。开发者可通过这些接口精细化控制检索单元的内容与状态，从而优化召回效果。所有接口均基于 RESTful 风格设计，需配合有效的 Endpoint 配置与鉴权信息使用。

## 核心功能与接口概览

切片管理模块包含四个主要操作：新增、查询、更新和删除。根据 [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md) 的定义，各接口路径如下：

| 操作 | HTTP 方法 | 接口路径 | 说明 |
| :--- | :--- | :--- | :--- |
| **新增切片** | POST | `/api/v1/indices/rag/index/chunk/create` | 向指定知识库添加新的切片内容 |
| **查询切片列表** | POST | `/api/v1/indices/rag/index/chunklist` | 分页获取知识库内的切片详情 |
| **更新切片** | POST | `/api/v1/indices/rag/index/chunk/update` | 修改现有切片的文本、标题或检索状态 |
| **删除切片** | POST | `/api/v1/indices/rag/index/chunk/delete` | 批量移除切片（不可逆） |

> **注意**：不同知识库类型（文档搜索、数据查询、图片问答、音视频搜索）对各接口的支持情况存在差异，具体限制见下文“适用场景与限制”。

## 关键参数说明

### 通用必填参数
*   `pipelineId` / `indexId`：知识库 ID。在创建知识库时由 `createIndex` 接口返回。
    *   *注*：新增、更新、删除接口使用字段名 `pipelineId`，而查询列表接口使用 `indexId`，两者值相同，均为知识库唯一标识。

### 新增切片 (`chunk/create`)
参考 [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md)，请求体核心结构如下：
*   `dataId` (可选)：文件 ID。对于文档搜索类知识库，用于指定切片所属文档；若文档尚在导入中调用此接口会报错。
*   `field` (必填)：切片内容对象。
    *   **文档搜索类**：固定 Key，包含 `content` (最大 6000 字符), `title` (最大 50 字符), `image_urls` (最多 10 张)。
    *   **数据查询/图片问答类**：Key 由 Excel 列标题决定，参与检索的表头为必填项。

### 查询切片列表 (`chunklist`)
参考 [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md)：
*   `pageNum` / `pageSize`：分页参数，默认每页 20 条，最大 100 条。
*   `docId`：按文档过滤。**文档搜索类和音视频搜索类必传**；数据查询和图片问答类无需传入。
*   响应中 `data.nodes[].metadata._id` 即为后续更新或删除操作所需的 `chunkId`。

### 更新切片 (`chunk/update`)
参考 [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md)：
*   `chunkId`：待修改切片的 ID，取自查询列表结果中的 `node.metadata._id`。
*   `content`：新内容，长度需在 **10-6000** 字符之间，且不能超过创建知识库时设定的最大分段长度。
*   `isDisplayedChunkContent`：布尔值，控制该切片是否参与检索。设为 `false` 可实现逻辑屏蔽而不物理删除。

### 删除切片 (`chunk/delete`)
参考 [删除切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md)：
*   `chunkIds`：字符串数组，单次请求最多包含 **10** 个切片 ID。

## 使用方式示例

以下以“新增文档搜索类切片”为例，展示标准调用流程：

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunk/create" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "pipelineId": "exg5ghdkag",
    "dataId": "file_2aaa9c62d6b243b5be26636fc65c279f_12326038",
    "field": {
      "content": "阿里云百炼 Knowledge Studio 支持多种文档格式的解析...",
      "title": "文档解析与切片",
      "image_urls": ["https://example.com/images/chunk-flow.png"]
    }
  }'
```

其中 `$BASE_URL` 格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`。

## 限制与注意事项

1.  **幂等性与限流**：
    *   新增切片接口具有幂等性，但频繁调用会被限流，频率请勿超过 **10 次/秒**。
    *   删除操作不可逆，请谨慎执行。

2.  **知识库类型兼容性**：
    *   **支持**：文档搜索类 (document)、数据查询类 (table)、图片问答类 (image)。
    *   **不支持**：音视频搜索类 (multimedia) 的新增切片操作。
    *   **数据源限制**：数据查询和图片问答类知识库仅支持表格数据集（Excel）作为数据源进行切片管理。

3.  **前置条件**：
    *   目标文档必须已完成导入（状态为 `FINISH`）才能添加切片。若在导入过程中调用新增接口，将返回 `Required parameter(dataId) missing or invalid` 错误，这通常意味着文档尚未就绪，而非参数本身错误。

4.  **内容长度约束**：
    *   新增切片 `content` 最大长度为 6000 字符。
    *   更新切片 `content` 长度必须在 10 到 6000 字符之间。

## 来源文档

- [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-chunk)
- [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-chunks)
- [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-chunks)
- [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-chunk)
- [删除切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-chunk)


