# rag api rag api chunks

切片管理 API 提供对知识库中切片（Chunk）的增删改查能力，是百炼 RAG API 的数据维护入口。通过这组接口，开发者可以在文档自动解析之外手动补充、修正或清理知识库内容，实现更精细的知识运营。完整接口清单见 [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md)。

## 支持的知识库类型与接口概览

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| 新增切片 | `POST /api/v1/indices/rag/index/chunk/create` | 向指定知识库添加切片，具有幂等性 |
| 查询切片列表 | `POST /api/v1/indices/rag/index/chunklist` | 分页查询切片，返回 `data.nodes` 与 `data.total` |
| 更新切片 | `POST /api/v1/indices/rag/index/chunk/update` | 修改切片内容、标题及检索可见性 |
| 删除切片 | `POST /api/v1/indices/rag/index/chunk/delete` | 批量删除，单次最多 10 个，不可逆 |

各接口对知识库类型的支持情况：

- **新增**：支持文档搜索类（document）、数据查询类（table）、图片问答类（image）；不支持音视频搜索类（multimedia）。table/image 类仅支持 Excel 表格数据源。
- **查询**：`docId` 过滤参数在 document 和 multimedia 类知识库中必传，table/image 类无需传入。
- **更新/删除**：按切片 ID 操作，ID 从查询接口的 `metadata._id` 获取。

> **注意**：[新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md) 明确不支持 multimedia 类知识库，但 [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md) 的 `docId` 说明中包含音视频搜索类。即 multimedia 类知识库的切片只能由系统导入产生，可查询但无法通过本组 API 手动新增。

## 关键参数

### 公共约定

- `BASE_URL`：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，`{workspace_id}` 为业务空间 ID。
- 鉴权：请求头 `Authorization: Bearer $BAILIAN_API_KEY`。调用前需完成 Endpoint 与鉴权配置。
- 知识库 ID：来源于 createIndex 接口返回的 `data.pipelineId`。**注意字段名不统一**：新增/更新/删除使用 `pipelineId`，查询列表使用 `indexId`，取值相同。

### 新增切片（field 结构因类型而异）

- **document 类**：固定 key。`content`（必填，≤6000 字符）、`title`（选填，≤50 字符）、`image_urls`（选填，数组，最多 10 张）。
- **table/image 类**：key 为 Excel 列标题，参与检索或回复的表头必填。取值约束：String ≤6000；时间为 13 位毫秒时间戳；Long 为整数且 ≤2147483647；Double 支持小数；`image_url` 最多 5 张，多张用英文逗号拼接为一个字符串。
- `dataId`：文件 ID（addFile 返回的 `fileId`），document 类用于指定切片所属文档。

### 更新切片

| 字段 | 必填 | 约束 |
| --- | --- | --- |
| `chunkId` | 是 | 取 listChunks 返回的 `node.metadata._id` |
| `dataId` | 是 | 可取 `node.metadata.doc_id` |
| `content` | 是 | 10–6000 字符，且不超过建库时设定的最大分段长度 |
| `title` | 否 | 0–50 字符；传空字符串清空标题，不传则保持不变 |
| `isDisplayedChunkContent` | 是 | 控制切片是否参与知识库检索 |

> **注意**：新增接口对 `content` 只规定上限 6000，而 [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md) 要求下限 10 字符。建议新增时也保证内容不少于 10 字符，避免后续更新失败。

### 查询与删除

- 查询：`pageNum` 从 1 开始（默认 1）；`pageSize` 默认 20，最大 100。响应 `metadata` 中含 `_id`、`doc_id`、`hier_title`（`|` 分隔的层级标题）、`_chunk_status`（0 表示成功）、`is_displayed_chunk_content` 等字段。
- 删除：`chunkIds` 为字符串数组，单次最多 10 个。

## 使用方式

典型工作流：确认文档导入完成 → 新增切片 → 查询获取切片 ID → 更新或删除。

```bash
# 1. 新增切片（document 类）
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunk/create" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "pipelineId": "exg5ghdkag",
    "dataId": "file_xxx",
    "field": {
      "content": "切片正文内容……",
      "title": "切片标题"
    }
  }'

# 2. 查询切片，获取 metadata._id
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunklist" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"indexId": "exg5ghdkag", "pageNum": 1, "pageSize": 20, "docId": "file_xxx"}'

# 3. 批量删除
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunk/delete" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"pipelineId": "exg5ghdkag", "chunkIds": ["chunk_abc123", "chunk_def456"]}'
```

成功响应统一包含 `code: "Success"`、`status_code: 200`、`success: true`、`status: "SUCCESS"` 及 `request_id`（排查问题时需提供）。

## 限制与注意事项

- **前置状态**：目标文档必须已完成导入（查询文档列表中状态为 `FINISH`）才能新增切片。文档导入中调用会返回 `Required parameter(dataId) missing or invalid`——该报错不代表 `dataId` 本身有误，请先检查文档状态。
- **限流**：新增接口频率不得超过 10 次/秒；接口幂等，重试安全。
- **删除不可逆**：删除后切片无法恢复，单次上限 10 个，超出需分批调用。
- **检索开关**：更新时 `isDisplayedChunkContent=false` 可使切片保留但不参与检索，适合临时下线内容而非直接删除。
- **常见错误码**：`400 Index.InvalidParameter`（参数无效）、`401 InvalidApiKey`（API Key 无效或缺失）。

## 来源文档

- [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-chunks)
- [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-chunk)
- [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-chunks)
- [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-chunk)
- [删除切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-chunk)


