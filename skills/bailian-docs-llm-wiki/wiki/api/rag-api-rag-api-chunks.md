# rag api rag api chunks

切片（Chunk）是知识库中参与检索与回复的最小内容单元。百炼 RAG API 提供一组切片管理接口，支持对已导入知识库的内容进行新增、查询、更新和删除，用于人工修正解析结果、补充自定义问答内容或下线过期知识。全部接口均为 `POST` 请求，入口与鉴权方式统一，详见 [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md)。

## 接口一览

| 操作 | 路径 | 说明 |
| --- | --- | --- |
| 新增切片 | `POST /api/v1/indices/rag/index/chunk/create` | 向指定知识库追加一条切片 |
| 查询切片列表 | `POST /api/v1/indices/rag/index/chunklist` | 分页查询切片，支持按文档过滤 |
| 更新切片 | `POST /api/v1/indices/rag/index/chunk/update` | 修改切片正文、标题及检索开关 |
| 删除切片 | `POST /api/v1/indices/rag/index/chunk/delete` | 批量删除，单次最多 10 个 |

## 支持的知识库类型

- **新增切片**：支持文档搜索类（`document`）、数据查询类（`table`）、图片问答类（`image`）；**不支持**音视频搜索类（`multimedia`）。其中 `table` 与 `image` 仅支持表格数据集（Excel）数据源。
- **查询切片列表**：`docId` 过滤在文档搜索类与音视频搜索类知识库中必传，数据查询类与图片问答类无需传入。
- **更新 / 删除切片**：以 `pipelineId` + 切片 ID 定位，操作对象为已存在的切片。

> **注意**：[新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md) 明确不支持 `multimedia` 知识库，而 [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md) 的 `docId` 说明中包含音视频搜索类。即音视频类知识库的切片只能查询、不能通过 API 新增，请勿按同一套流程处理。

## 关键参数

### 公共参数

| 字段 | 适用接口 | 说明 |
| --- | --- | --- |
| `pipelineId` | create / update / delete | 知识库 ID，取 `createIndex` 返回的 `data.pipelineId` |
| `indexId` | chunklist | 同为知识库 ID（`createIndex` 的 `data.pipelineId`），仅字段名不同 |
| `dataId` | create（选填）/ update（必填） | 文件 ID，取 `addFile` 返回的 `fileId`，或列表结果的 `node.metadata.doc_id` |
| `docId` | chunklist | 按文档过滤，取查询文档列表接口返回的文档 ID |
| `chunkId` / `chunkIds` | update / delete | 切片 ID，取列表结果的 `node.metadata._id` |

> **注意**：知识库 ID 在查询接口中叫 `indexId`，在写操作接口中叫 `pipelineId`，二者取值相同；`dataId` 在新增时为选填、在更新时为必填。拼装通用请求体时需按接口区分字段名与必填性。

### 新增切片的 `field`

`field` 为对象，结构随知识库类型变化：

- **document（固定 key）**
  - `content`：string，必填，正文，最大 6000。
  - `title`：string，选填，最大 50。
  - `image_urls`：array\<string\>，选填，最多 10 张。
- **table / image（key 不固定）**：key 为 Excel 列标题，value 为对应列值；参与检索或回复的表头必填。取值约束：
  - String：最大长度 6000；
  - 时间类型：13 位毫秒时间戳；
  - Long：整数，最大 2147483647；
  - Double：支持小数；
  - `image_url`：最多 5 张，多张用英文逗号拼接为**一个字符串**。

### 更新切片的字段约束

- `content`：必填，长度 **10~6000** 字符，且不得超过创建知识库时设定的最大分段长度。
- `title`：选填，0~50 字符；传空字符串清空标题，不传则保持原值。
- `isDisplayedChunkContent`：必填 boolean，控制该切片是否参与知识库检索（对应列表返回的 `metadata.is_displayed_chunk_content`）。

> **注意**：新增接口对 `content` 只规定上限 6000，未声明下限；更新接口要求至少 10 字符。若新增了短于 10 字符的切片，后续调用更新接口可能被参数校验拒绝，建议写入时即保证正文不少于 10 字符。

## 使用方式

### 前置条件

已完成 Endpoint 与鉴权配置：

- `BASE_URL` = `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`{workspace_id}` 为业务空间 ID）
- 请求头：`Authorization: Bearer $BAILIAN_API_KEY`、`Content-Type: application/json`

### 典型流程

1. 通过 `addFile` 导入文档，轮询查询文档列表直至状态为 `FINISH`。
2. 调用 `chunk/create` 追加自定义切片。
3. 调用 `chunklist` 分页获取切片，记录 `metadata._id` 与 `metadata.doc_id`。
4. 用上一步的 ID 调用 `chunk/update` 修正内容，或 `chunk/delete` 批量下线。

### 新增切片（document）

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunk/create" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "pipelineId": "exg5ghdkag",
    "dataId": "file_2aaa9c62d6b243b5be26636fc65c279f_12326038",
    "field": {
      "content": "阿里云百炼 Knowledge Studio 支持多种文档格式的解析，包括 PDF、Word、PPT 等。",
      "title": "文档解析与切片",
      "image_urls": ["https://example.com/images/chunk-flow.png"]
    }
  }'
```

### 新增切片（table，Excel 数据源）

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunk/create" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "pipelineId": "exg5ghdkag",
    "dataId": "file_xxx",
    "field": {
      "Product Name": "Wireless Bluetooth Headphones",
      "Publish Time": 1752624000000,
      "Stock Quantity": 1580,
      "Unit Price": 299.99,
      "image_url": "https://example.com/a.jpg,https://example.com/b.jpg"
    }
  }'
```

### 分页查询

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunklist" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"indexId": "your_index_id", "pageNum": 1, "pageSize": 10}'
```

`pageNum` 从 1 开始，默认 1；`pageSize` 默认 20，最大 100。响应中 `data.total` 为切片总数，`data.nodes` 为切片数组，常用元数据字段：

| 字段 | 说明 |
| --- | --- |
| `metadata._id` | 切片全局唯一标识，更新/删除时使用 |
| `metadata.doc_id` / `doc_name` | 所属文档 ID / 名称 |
| `metadata.title` / `hier_title` | 标题 / 层级标题路径（以 `\|` 分隔） |
| `metadata.content`、`text` | 切片正文 |
| `metadata.image_url` | 关联图片地址数组 |
| `metadata._chunk_id` / `_block_id` | 文档内切片序号 / 块序号 |
| `metadata._chunk_status` | 处理状态码，`0` 表示成功 |
| `metadata.is_displayed_chunk_content` | 是否参与检索 |
| `score` | 相关性分数，列表查询通常为 0 |
| `data.isDowngrade` | 是否发生检索降级 |

### 更新与删除

```bash
# 更新
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunk/update" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" -H "Content-Type: application/json" \
  -d '{"pipelineId":"your_index_id","chunkId":"chunk_abc123","dataId":"data_xyz789",
       "content":"更新后的切片内容，长度需在 10-6000 字符之间。",
       "title":"更新后的标题","isDisplayedChunkContent":true}'

# 删除（单次最多 10 个）
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunk/delete" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" -H "Content-Type: application/json" \
  -d '{"pipelineId":"your_index_id","chunkIds":["chunk_abc123","chunk_def456"]}'
```

## 响应与错误处理

成功统一返回 HTTP 200，公共字段：`code`（`Success`）、`status_code`、`success`、`message`（`success`）、`status`（`SUCCESS` / `FAILED`）、`request_id`。排查问题时请提供 `request_id`。删除成功时 `data` 为空对象。

| HTTP | 错误码 | 错误信息 | 处理建议 |
| --- | --- | --- | --- |
| 400 | `Index.InvalidParameter` | `Required parameter missing or invalid.` | 校验必填字段、长度与类型约束 |
| 401 | `InvalidApiKey` | `Invalid API-key provided.` | 检查 API Key 与业务空间 Endpoint 是否匹配 |

> **注意**：文档仍在导入（状态非 `FINISH`）时调用新增切片，会返回 `Required parameter(dataId) missing or invalid`。该提示**不代表 `dataId` 本身有误**，应先确认文档导入完成，参见 [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md)。

## 限制与注意事项

- **调用频率**：新增切片接口具有幂等性，但频繁调用会被限流，频率请勿超过 **10 次/秒**；批量写入需自行做速率控制与重试。
- **删除不可逆**：删除后切片无法恢复，单次最多 10 个，超过需分批；详见 [删除切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md)。
- **长度上限双重约束**：更新时正文既受 10~6000 字符限制，也受知识库创建时的最大分段长度限制，取两者更严格值。
- **图片数量差异**：document 类 `image_urls` 最多 10 张（数组）；table/image 类 `image_url` 最多 5 张（逗号拼接字符串）。
- **检索开关**：仅需临时下线某条切片时，优先用 [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md) 将 `isDisplayedChunkContent` 置为 `false`，避免不可逆删除。
- **分页遍历**：`pageSize` 上限 100，全量导出需按 `data.total` 循环翻页；不要依赖 `score` 排序（列表查询下通常为 0）。

## 来源文档

- [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-chunks)
- [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-chunk)
- [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-chunks)
- [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-chunk)
- [删除切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-chunk)


