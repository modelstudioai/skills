# rag api rag api chunks

切片管理 API 提供对知识库中切片（Chunk）的增删改查能力，是百炼 RAG API 的核心组成部分。通过这组接口，开发者可以精细控制知识库的内容粒度——手动新增切片、按文档分页查询、更新切片正文与检索可见性，以及批量删除不再需要的切片。所有接口均为 POST 请求，使用统一的 Endpoint 和 Bearer Token 鉴权方式。

## 接口总览

| 操作 | 路径 | 说明 |
|------|------|------|
| [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md) | `/api/v1/indices/rag/index/chunk/create` | 向指定知识库添加切片内容 |
| [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md) | `/api/v1/indices/rag/index/chunklist` | 分页查询知识库中的切片 |
| [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md) | `/api/v1/indices/rag/index/chunk/update` | 修改指定切片的内容与属性 |
| [删除切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md) | `/api/v1/indices/rag/index/chunk/delete` | 批量删除切片，单次最多 10 个 |

完整的接口目录见 [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md)。

## 支持的知识库类型

不同接口对知识库类型的支持范围存在差异：

| 知识库类型 | 新增切片 | 查询切片列表 | 更新切片 | 删除切片 |
|-----------|---------|------------|---------|---------|
| 文档搜索类（document） | ✅ | ✅（需传 `docId`） | ✅ | ✅ |
| 数据查询类（table） | ✅（仅 Excel 数据源） | ✅（无需 `docId`） | ✅ | ✅ |
| 图片问答类（image） | ✅（仅 Excel 数据源） | ✅（无需 `docId`） | ✅ | ✅ |
| 音视频搜索类（multimedia） | ❌ | ✅（需传 `docId`） | — | — |

> **注意**：新增切片不支持音视频搜索类知识库，但查询切片列表支持该类型且要求必传 `docId`。开发时需注意这一差异。

## 关键参数说明

### 公共参数

- **Endpoint**：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，其中 `{workspace_id}` 为业务空间 ID。
- **鉴权**：请求头 `Authorization: Bearer $BAILIAN_API_KEY`。
- **知识库 ID**：各接口字段名不统一——新增/更新/删除使用 `pipelineId`，查询列表使用 `indexId`，值均来自 `createIndex` 返回的 `data.pipelineId`。

### 新增切片的 `field` 结构

`field` 的结构因知识库类型而异：

**文档搜索类（document）**——固定 key：

| 子字段 | 必填 | 类型 | 约束 |
|--------|------|------|------|
| `content` | 是 | string | 最大 6000 字符 |
| `title` | 否 | string | 最大 50 字符 |
| `image_urls` | 否 | array\<string\> | 最多 10 张 |

**数据查询类 / 图片问答类**——key 由 Excel 列标题决定，参与检索或回复的表头为必填。各数据类型约束：String ≤ 6000 字符；时间为 13 位毫秒时间戳；Long ≤ 2147483647；Double 支持小数；`image_url` 最多 5 张，多张用英文逗号拼接为一个字符串。

### 更新切片的关键约束

- `content` 长度须在 **10–6000 字符**之间，且不能超过创建知识库时设定的最大分段长度。
- `isDisplayedChunkContent`（boolean，必填）控制切片是否参与检索。
- `title` 传入空字符串可清空标题；不传则保持原值。

### 查询切片的分页参数

- `pageNum`：页码，从 1 开始，默认 1。
- `pageSize`：每页数量，默认 20，最大 100。
- `docId`：按文档过滤，文档搜索类和音视频搜索类必传。

## 使用示例

### 新增切片（文档搜索类）

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunk/create" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "pipelineId": "exg5ghdkag",
    "dataId": "file_2aaa9c62d6b243b5be26636fc65c279f_12326038",
    "field": {
      "content": "阿里云百炼支持多种文档格式的解析，包括 PDF、Word、PPT 等。",
      "title": "文档解析与切片",
      "image_urls": ["https://example.com/images/chunk-flow.png"]
    }
  }'
```

### 查询切片列表

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunklist" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "indexId": "your_index_id",
    "pageNum": 1,
    "pageSize": 10
  }'
```

响应中 `data.nodes` 为切片数组，每个元素的 `metadata._id` 即为切片 ID（用于更新和删除），`metadata.doc_id` 为所属文档 ID。

### 批量删除切片

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunk/delete" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "pipelineId": "your_index_id",
    "chunkIds": ["chunk_abc123", "chunk_def456"]
  }'
```

## 限制与注意事项

1. **文档导入状态前置检查**：新增切片前，目标文档必须已完成导入（状态为 `FINISH`）。若文档仍在导入中，接口会返回 `Required parameter(dataId) missing or invalid`，该错误并非 `dataId` 本身有误。
2. **频率限制**：新增切片接口具有幂等性，调用频率不得超过 **10 次/秒**。
3. **删除不可逆**：删除操作无法恢复，单次最多删除 10 个切片。
4. **内容长度差异**：新增切片时 `content` 无最小长度要求（最大 6000），而更新切片要求最少 10 字符。

> **注意**：新增切片与更新切片对 `content` 的最小长度要求不一致——新增无下限，更新要求 ≥ 10 字符。如果通过新增接口写入了短于 10 字符的切片，后续更新时需将内容补充至 10 字符以上。

5. **统一错误码**：所有接口共享以下错误码：

| HTTP 状态码 | 错误码 | 含义 |
|------------|--------|------|
| 400 | `Index.InvalidParameter` | 请求参数无效或缺失 |
| 401 | `InvalidApiKey` | API Key 无效或缺失 |

## 来源文档

- [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-chunks)
- [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-chunk)
- [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-chunks)
- [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-chunk)
- [删除切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-chunk)


