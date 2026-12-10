# rag api rag api chunks

切片（Chunk）管理 API 用于对百炼知识库中的切片进行增、删、改、查，适用于自动切分结果不理想时的人工修正、补充问答对或清理无效内容等场景。四个接口均为 `POST` 请求，共用同一套 Endpoint 与 API Key 鉴权方式。接口清单见 [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md)。

## 接口一览

| 操作 | 路径 | 说明 |
| --- | --- | --- |
| 新增切片 | `POST /api/v1/indices/rag/index/chunk/create` | 向指定知识库/文档追加切片 |
| 查询切片列表 | `POST /api/v1/indices/rag/index/chunklist` | 分页查询切片，返回 `data.nodes` 与 `data.total` |
| 更新切片 | `POST /api/v1/indices/rag/index/chunk/update` | 修改单个切片的内容、标题、检索可见性 |
| 删除切片 | `POST /api/v1/indices/rag/index/chunk/delete` | 批量删除，单次最多 10 个 |

`BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`{workspace_id}` 为业务空间 ID），请求头需带 `Authorization: Bearer $BAILIAN_API_KEY` 与 `Content-Type: application/json`。

## 支持的知识库类型

| 知识库类型 | 新增切片 | `field` 结构 | 查询时 `docId` |
| --- | --- | --- | --- |
| 文档搜索类 document | 支持 | 固定 key：`content` / `title` / `image_urls` | 必传 |
| 数据查询类 table | 支持（仅 Excel 数据源） | key 为 Excel 列标题 | 无需传入 |
| 图片问答类 image | 支持（仅 Excel 数据源） | key 为 Excel 列标题 | 无需传入 |
| 音视频搜索类 multimedia | 不支持 | — | 必传 |

> **注意**：[新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md) 明确不支持音视频搜索类（multimedia）知识库，而 [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md) 仍要求音视频类知识库传入 `docId`。即音视频类切片只能查询，不能通过本组接口写入。

## 关键参数

### 新增切片

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `pipelineId` | 是 | string | 知识库 ID，取 `createIndex` 返回的 `data.pipelineId` |
| `dataId` | 否 | string | 文件 ID，取 `addFile` 返回的 `fileId`；document 类用于指定切片所属文档 |
| `field` | 是 | object | 切片内容键值对，结构随知识库类型变化 |

`field` 取值约束：

- **document 类**：`content`（string，必填，≤6000）、`title`（string，选填，≤50）、`image_urls`（array\<string\>，选填，最多 10 张）。
- **table / image 类**：key 由 Excel 列标题决定，参与检索或回复的表头必填。String ≤6000；时间类型为 13 位毫秒时间戳；Long 为整数且 ≤2147483647；Double 支持小数；`image_url` 最多 5 张，多张用英文逗号拼接为一个字符串。

### 查询切片列表

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `indexId` | 是 | string | 知识库 ID，同样取 `createIndex` 的 `data.pipelineId` |
| `pageNum` | 否 | integer | 页码，从 1 开始，默认 1 |
| `pageSize` | 否 | integer | 每页数量，默认 20，最大 100 |
| `docId` | 否 | string | 按文档过滤；document / multimedia 必传，table / image 不传 |

响应中每个 `node` 包含 `score`（列表查询通常为 0）、`text` 和 `metadata`。常用 `metadata` 字段：

- `_id`：切片全局唯一标识，**更新/删除时的 `chunkId` 取此值**。
- `doc_id` / `doc_name`：所属文档 ID 与名称，`doc_id` 可作为更新接口的 `dataId`。
- `title` / `hier_title` / `content`：标题、层级标题路径（`|` 分隔）、正文。
- `_chunk_id` / `_block_id`：文档内切片序号、块序号。
- `_chunk_status` / `_chunk_status_message`：处理状态，`0` 表示成功。
- `is_displayed_chunk_content`：是否参与知识库检索。
- `pipeline_id` / `workspace_id`、`doc_url` / `file_path` / `image_url`。

> **注意**：查询接口的知识库参数名为 `indexId`，而新增/更新/删除均为 `pipelineId`，两者取值相同但字段名不可混用。此外响应字段表中列出的 `nid`、`source` 未出现在示例 JSON 中，解析时应做缺省处理。

### 更新切片

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `pipelineId` | 是 | string | 知识库 ID |
| `chunkId` | 是 | string | 取 listChunks 的 `node.metadata._id` |
| `dataId` | 是 | string | 文件 ID，可取 `node.metadata.doc_id` |
| `content` | 是 | string | 长度 10–6000 字符，且不超过建库时设定的最大分段长度 |
| `title` | 否 | string | 0–50 字符；传空串清空标题，不传则保持原值 |
| `isDisplayedChunkContent` | 是 | boolean | 是否参与检索 |

> **注意**：新增接口对 `content` 只规定上限 6000，更新接口额外要求下限 10 字符并受建库最大分段长度约束。若新增时写入了少于 10 字符的切片，后续更新会被拒绝。另外，更新接口的 `dataId` 为必填，而新增接口中为选填。

### 删除切片

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `pipelineId` | 是 | string | 知识库 ID |
| `chunkIds` | 是 | array\<string\> | 切片 ID 列表，单次最多 10 个 |

删除不可逆，删除后无法恢复。

## 使用方式

典型流程：确认文档导入完成 → 查询切片拿到 `_id` / `doc_id` → 新增、更新或删除。

1. **新增**（document 类）：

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

2. **查询定位切片**：

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunklist" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"indexId": "your_index_id", "docId": "file_xxx", "pageNum": 1, "pageSize": 100}'
```

3. **更新**（`chunkId` 用上一步的 `metadata._id`）：

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunk/update" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "pipelineId": "your_index_id",
    "chunkId": "llm-xxxx_your_kb_id_file_xxxx_0_0",
    "dataId": "file_xxx",
    "content": "更新后的切片内容，长度需在 10-6000 字符之间。",
    "title": "更新后的标题",
    "isDisplayedChunkContent": true
  }'
```

4. **批量删除**：

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunk/delete" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"pipelineId": "your_index_id", "chunkIds": ["chunk_abc123", "chunk_def456"]}'
```

成功响应统一包含 `code: "Success"`、`status_code: 200`、`success: true`、`status: "SUCCESS"` 与 `request_id`；查询接口额外返回 `data`，删除接口的 `data` 为空对象。排查问题时请提供 `request_id`。

> **注意**：[更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md) 与 [删除切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md) 的示例使用了 `chunk_abc123` 这类占位 ID，实际 `_id` 形如 `llm-xxxx_<kbId>_<fileId>_0_0`，务必以 listChunks 返回值为准，不要自行拼接。

## 限制和注意事项

- **前置状态**：目标文档必须导入完成（查询文档列表中状态为 `FINISH`）才能新增切片。导入中调用会返回 `Required parameter(dataId) missing or invalid`，该报错并不表示 `dataId` 本身有误。
- **限流与幂等**：新增切片接口具有幂等性，调用频率请勿超过 10 次/秒；批量写入需自行做节流与重试。
- **批量上限**：删除单次最多 10 个 `chunkIds`；查询 `pageSize` 最大 100，超过需翻页。
- **长度限制**：正文 ≤6000 字符（更新时 ≥10 且不超过建库最大分段长度），标题 ≤50 字符。
- **图片数量**：document 类 `image_urls` 最多 10 张；table / image 类 `image_url` 最多 5 张且用英文逗号拼接。
- **检索可见性**：`isDisplayedChunkContent`（更新入参）与 `metadata.is_displayed_chunk_content`（查询出参）对应，设为 `false` 可保留切片但不参与检索，是删除之外的软下线手段。
- **数据源约束**：table / image 类知识库仅支持 Excel 数据源，`field` 的 key 必须与表头一致，参与检索或回复的列不可缺失。

## 错误码

新增、更新、删除接口返回一致的通用错误：

| HTTP 状态码 | 错误码 | 错误信息 | 说明 |
| --- | --- | --- | --- |
| 400 | `Index.InvalidParameter` | `Required parameter missing or invalid.` | 请求参数无效（含文档未导入完成的情况） |
| 401 | `InvalidApiKey` | `Invalid API-key provided.` | API Key 无效或缺失 |

## 来源文档

- [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-chunks)
- [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-chunk)
- [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-chunks)
- [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-chunk)
- [删除切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-chunk)


