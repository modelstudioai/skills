# rag api rag api chunks

切片（Chunk）是知识库检索的最小单元。百炼 RAG API 提供一组切片管理接口，支持对已导入文档的切片进行新增、分页查询、更新和批量删除，用于人工修正自动切分结果、补充问答对或剔除噪声内容。接口总览见 [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md)。

## 接口一览

所有接口均为 **POST**，路径前缀 `/api/v1/indices/rag/index/`。

| 操作 | 路径 | 知识库 ID 字段 | 说明 |
| --- | --- | --- | --- |
| 新增切片 | `chunk/create` | `pipelineId` | 幂等，≤ 10 次/秒 |
| 查询切片列表 | `chunklist` | `indexId` | 分页，`pageSize` ≤ 100 |
| 更新切片 | `chunk/update` | `pipelineId` | 单个切片 |
| 删除切片 | `chunk/delete` | `pipelineId` | 批量，单次 ≤ 10 个，不可逆 |

> **注意**：知识库 ID 的字段名不统一——[查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md) 使用 `indexId`，其余三个接口使用 `pipelineId`，取值均为 `createIndex` 返回的 `data.pipelineId`。封装 SDK 时需按接口区分。

## 支持的知识库类型

| 知识库类型 | 新增 | 查询 | `field` 结构 |
| --- | --- | --- | --- |
| 文档搜索类 `document` | 支持 | 支持（`docId` 必传） | 固定 key：`content` / `title` / `image_urls` |
| 数据查询类 `table` | 支持（仅 Excel 数据源） | 支持（无需 `docId`） | key 为 Excel 列标题 |
| 图片问答类 `image` | 支持（仅 Excel 数据源） | 支持（无需 `docId`） | key 为 Excel 列标题 |
| 音视频搜索类 `multimedia` | 不支持 | 支持（`docId` 必传） | — |

> **注意**：[新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md) 明确不支持 `multimedia`，而查询接口的 `docId` 说明中又将音视频搜索类列为必传场景。二者并不冲突（写入不支持、读取支持），但意味着音视频类知识库的切片只能由系统导入产生，无法通过 API 手工新增。

## 通用约定

- `BASE_URL`：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，`{workspace_id}` 为业务空间 ID。
- 鉴权：请求头 `Authorization: Bearer $BAILIAN_API_KEY`，`Content-Type: application/json`。
- 公共响应字段：`code`（成功为 `Success`）、`status_code`、`success`、`message`、`status`（`SUCCESS` / `FAILED`）、`request_id`（排查问题时提供）。

## 关键参数

### 新增切片 `chunk/create`

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `pipelineId` | 是 | string | 知识库 ID |
| `dataId` | 否 | string | 文件 ID（`addFile` 返回的 `fileId`），document 类用于指定所属文档 |
| `field` | 是 | object | 切片内容键值对，结构随知识库类型变化 |

`field` 取值约束：

- **document 类**：`content`（string，必填，≤ 6000）、`title`（string，选填，≤ 50）、`image_urls`（array\<string\>，选填，≤ 10 张）。
- **table / image 类**：key 为 Excel 列标题，参与检索或回复的表头必填。String ≤ 6000；时间类型为 13 位毫秒时间戳；Long 为整数且 ≤ 2147483647；Double 支持小数；`image_url` 类型最多 5 张，多张用英文逗号拼接为**一个字符串**。

### 查询切片列表 `chunklist`

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `indexId` | 是 | string | 知识库 ID |
| `pageNum` | 否 | integer | 从 1 开始，默认 1 |
| `pageSize` | 否 | integer | 默认 20，最大 100 |
| `docId` | 否 | string | 按文档过滤；document / multimedia 类必传 |

响应中 `data.total` 为切片总数，`data.nodes` 为切片数组。每个 node 含 `text`、`score`（列表查询通常为 0）与 `metadata`，常用元数据字段：

- `_id`：切片全局唯一标识，**更新/删除时的 `chunkId` 取此值**。
- `doc_id` / `doc_name`：所属文档 ID 与名称，`doc_id` 即更新接口的 `dataId`。
- `title` / `hier_title`：标题与按 `|` 分隔的层级标题路径。
- `_chunk_id` / `_block_id`：文档内切片序号、块序号。
- `_chunk_status` / `_chunk_status_message`：处理状态，`0` 表示成功。
- `is_displayed_chunk_content`：是否参与知识库检索。
- `pipeline_id` / `workspace_id`、`doc_url` / `file_path` / `image_url`。

### 更新切片 `chunk/update`

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `pipelineId` | 是 | string | 知识库 ID |
| `chunkId` | 是 | string | 取 `listChunks` 的 `node.metadata._id` |
| `dataId` | 是 | string | 取 `node.metadata.doc_id` 或 `addFile` 的 `fileId` |
| `content` | 是 | string | 10–6000 字符，且不超过建库时设定的最大分段长度 |
| `title` | 否 | string | 0–50 字符；传空串清空，不传则保持原值 |
| `isDisplayedChunkContent` | 是 | boolean | 是否参与检索 |

详见 [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md)。

> **注意**：新增接口的 `content` 只规定上限 6000，更新接口额外要求下限 10 字符并受建库最大分段长度约束。因此新增成功的短切片（< 10 字符）可能无法原样更新，需补足长度。另外 `isDisplayedChunkContent` 在更新时为必填，新增接口的 `field` 中并无对应字段，新建切片的检索可见性由系统默认决定。

### 删除切片 `chunk/delete`

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `pipelineId` | 是 | string | 知识库 ID |
| `chunkIds` | 是 | array\<string\> | 切片 ID 列表，单次最多 10 个 |

操作不可逆，删除后无法恢复，详见 [删除切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md)。

## 使用方式

典型流程：**导入文档 → 等待状态 `FINISH` → 查询切片 → 更新/删除/新增**。

1. 新增（document 类）：

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunk/create" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "pipelineId": "exg5ghdkag",
    "dataId": "file_2aaa9c62d6b243b5be26636fc65c279f_12326038",
    "field": {
      "content": "阿里云百炼支持 PDF、Word、PPT 等文档格式的解析。",
      "title": "文档解析与切片",
      "image_urls": ["https://example.com/images/chunk-flow.png"]
    }
  }'
```

2. 查询并取出 `_id`、`doc_id`：

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunklist" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"indexId": "exg5ghdkag", "docId": "file_xxx", "pageNum": 1, "pageSize": 100}'
```

3. 更新（关闭某切片的检索可见性，实现“软下线”而非删除）：

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunk/update" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "pipelineId": "exg5ghdkag",
    "chunkId": "llm-xxxx_exg5ghdkag_file_xxx_0_0",
    "dataId": "file_xxx",
    "content": "更新后的切片内容，长度需在 10-6000 字符之间。",
    "title": "更新后的标题",
    "isDisplayedChunkContent": false
  }'
```

4. 批量删除（每批 ≤ 10 个，超出需自行分批）：

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunk/delete" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"pipelineId": "exg5ghdkag", "chunkIds": ["id_1", "id_2"]}'
```

table 类新增示例（key 由 Excel 列标题决定）：

```json
{
  "pipelineId": "exg5ghdkag",
  "dataId": "file_xxx",
  "field": {
    "Product Name": "Wireless Bluetooth Headphones",
    "Publish Time": 1752624000000,
    "Stock Quantity": 1580,
    "Unit Price": 299.99,
    "image_url": "https://example.com/a.jpg,https://example.com/b.jpg"
  }
}
```

## 限制和注意事项

- **导入状态前置**：目标文档须在查询文档列表中状态为 `FINISH` 才能新增切片。导入中调用会返回 `Required parameter(dataId) missing or invalid`，该报错**不代表 `dataId` 本身有误**，应先轮询文档状态。
- **限流**：新增接口幂等，调用频率不要超过 10 次/秒；批量写入需自行做速率控制与重试。
- **批量上限**：删除单次最多 10 个切片；查询 `pageSize` 最大 100，全量遍历需分页累加 `data.total`。
- **不可逆操作**：删除无回收站。若只是想让内容不被检索到，优先用更新接口把 `isDisplayedChunkContent` 置为 `false`。
- **ID 语义**：`chunkId` 必须使用 `metadata._id`（形如 `llm-{workspace}_{kb}_{file}_0_0`），不要使用 `_chunk_id`（文档内序号）。

> **注意**：更新与删除文档中的请求示例使用了 `chunk_abc123`、`data_xyz789` 这类占位 ID，与查询接口返回的真实 `_id` / `doc_id` 格式不一致，直接照抄会触发 `Index.InvalidParameter`。请以 `chunklist` 的实际返回值为准。

> **注意**：更新与删除的响应示例仅包含 `code`、`status_code`、`request_id`，但响应字段表中还列出了 `success`、`message`、`status`（删除另有 `data`）。解析响应时建议以 `status_code` 与 `code` 为主判据，对 `success` / `status` 做缺失兼容。

## 错误码

四个接口共用以下错误码：

| HTTP 状态码 | 错误码 | 错误信息 | 说明 |
| --- | --- | --- | --- |
| 400 | `Index.InvalidParameter` | `Required parameter missing or invalid.` | 请求参数无效（含文档未导入完成的场景） |
| 401 | `InvalidApiKey` | `Invalid API-key provided.` | API Key 无效或缺失 |

排查问题时请保留响应中的 `request_id`。

## 来源文档

- [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-chunks)
- [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-chunk)
- [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-chunks)
- [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-chunk)
- [删除切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-chunk)


