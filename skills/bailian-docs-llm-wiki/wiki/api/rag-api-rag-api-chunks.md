# rag api rag api chunks

切片管理 API 提供对知识库中切片（chunk）的增删改查能力，包括新增、查询列表、更新和删除四个接口。所有接口均为 POST 请求，需先完成 Endpoint 与鉴权配置（参见 API 总览与认证文档）。本页汇总各接口的路径、关键参数、使用方式及限制，便于开发者快速集成。

## 接口一览

| 操作 | 方法 | 路径 |
| --- | --- | --- |
| 新增切片 | POST | `/api/v1/indices/rag/index/chunk/create` |
| 查询切片列表 | POST | `/api/v1/indices/rag/index/chunklist` |
| 更新切片 | POST | `/api/v1/indices/rag/index/chunk/update` |
| 删除切片 | POST | `/api/v1/indices/rag/index/chunk/delete` |

完整入口见 [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md)。

**通用请求信息：**

- `BASE_URL`：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`{workspace_id}` 为业务空间 ID）
- 请求头：`Authorization: Bearer $BAILIAN_API_KEY`、`Content-Type: application/json`

## 支持的知识库类型

不同接口对知识库类型的支持范围不同：

- **新增切片**：支持文档搜索类（document）、数据查询类（table）、图片问答类（image）；**不支持**音视频搜索类（multimedia）。其中 table / image 类仅支持表格数据集（Excel）数据源。详见 [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md)。
- **查询切片列表**：`docId` 过滤在文档搜索类和音视频搜索类知识库中必传；数据查询类和图片问答类无需传入。

> **注意**：新增切片明确不支持音视频搜索类（multimedia），但查询切片列表的 `docId` 说明中包含音视频搜索类。两者覆盖范围不一致，集成时请以各接口实际约束为准。

## 关键参数

### 新增切片（create）

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `pipelineId` | 是 | string | 知识库 ID（createIndex 返回的 `data.pipelineId`） |
| `dataId` | 否 | string | 文件 ID（addFile 返回的 `fileId`），document 类用于指定所属文档 |
| `field` | 是 | object | 切片内容，结构随知识库类型而异 |

`field` 结构：

- **document 类**（固定 key）：`content`（string，必填，最大 6000）、`title`（string，选填，最大 50）、`image_urls`（array\<string\>，选填，最多 10 张）。
- **table / image 类**（key 由 Excel 列标题决定，参与检索或回复的表头必填）：String 最大 6000；时间类型为 13 位毫秒时间戳；Long 为整数，最大 2147483647；Double 支持小数；`image_url` 最多 5 张，多张用英文逗号拼接为一个字符串。

### 查询切片列表（chunklist）

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `indexId` | 是 | string | 知识库 ID（即 createIndex 返回的 `data.pipelineId`） |
| `pageNum` | 否 | integer | 页码，从 1 开始，默认 1 |
| `pageSize` | 否 | integer | 每页数量，默认 20，最大 100 |
| `docId` | 否 | string | 按文档过滤（部分知识库类型必传，见上文） |

响应中 `data.nodes` 为切片数组，`data.total` 为总数。切片元数据关键字段：`metadata._id`（切片全局唯一标识，用作更新/删除的 chunkId）、`metadata.doc_id`（所属文档 ID）、`metadata.is_displayed_chunk_content`（是否参与检索）。详见 [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md)。

### 更新切片（update）

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `pipelineId` | 是 | string | 知识库 ID |
| `chunkId` | 是 | string | 待修改切片 ID，取 listChunks 的 `node.metadata._id` |
| `dataId` | 是 | string | 文件 ID，可取 listChunks 的 `node.metadata.doc_id` |
| `content` | 是 | string | 切片内容，长度 10–6000 字符，且不超过创建知识库时设定的最大分段长度 |
| `title` | 否 | string | 标题，0–50 字符；空字符串清空，不传则保持原值 |
| `isDisplayedChunkContent` | 是 | boolean | 是否参与检索 |

### 删除切片（delete）

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `pipelineId` | 是 | string | 知识库 ID |
| `chunkIds` | 是 | array\<string\> | 切片 ID 列表，单次最多 10 个 |

## 使用方式

以新增 document 类切片为例：

```bash
curl -X POST "$BASE_URL/api/v1/indices/rag/index/chunk/create" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "pipelineId": "exg5ghdkag",
    "dataId": "file_2aaa9c62d6b243b5be26636fc65c279f_12326038",
    "field": {
      "content": "阿里云百炼 Knowledge Studio 支持多种文档格式的解析。",
      "title": "文档解析与切片",
      "image_urls": ["https://example.com/images/chunk-flow.png"]
    }
  }'
```

典型工作流：先通过查询文档列表确认目标文档状态为 `FINISH` → 新增切片 → 用 chunklist 获取 `_id` → 按需 update 或 delete。

成功响应统一返回 HTTP 200，`code` 为 `Success`、`status` 为 `SUCCESS`，并携带 `request_id`（排查问题时请提供）。

## 限制与注意事项

- **幂等与限流**：新增切片接口具有幂等性，调用频率请勿超过 **10 次/秒**。
- **导入前置条件**：目标文档须已完成导入（状态 `FINISH`）后才能新增切片。文档仍在导入时调用会返回 `Required parameter(dataId) missing or invalid`——该错误并不代表 `dataId` 本身有误。
- **内容长度差异**：新增切片的 `content` 上限为 6000（未规定下限）；更新切片要求 **10–6000** 字符，且不得超过知识库的最大分段长度。

> **注意**：新增与更新对 content 长度的约束不一致（新增无最小长度要求，更新要求至少 10 字符）。若新增了短于 10 字符的切片，后续更新可能因长度校验失败，建议新增时即满足 10–6000 的范围。

- **删除不可逆**：删除后切片无法恢复，单次最多删除 10 个。
- **常见错误码**：`400 Index.InvalidParameter`（参数无效）、`401 InvalidApiKey`（API Key 无效或缺失）。

## 来源文档

- [切片管理](../../raw/application-api-reference/rag-api/rag-api-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-chunks)
- [新增切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-add-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-add-chunk)
- [更新切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-update-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-update-chunk)
- [查询切片列表](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-list-chunks.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-list-chunks)
- [删除切片](../../raw/application-api-reference/rag-api/rag-api-chunks/rag-api-delete-chunk.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-delete-chunk)


