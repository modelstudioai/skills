# rag api rag api wiki generation

Wiki 生成 API 用于管理知识库的 Wiki 自动生成流程，包括进度查询、取消生成、目录浏览、链接图谱查询、总览获取和统计信息查询。所有接口均为 POST 方法，需先完成 Endpoint 与鉴权配置，且大部分接口要求知识库已开启 Wiki 功能。本文汇总各接口的核心参数、调用方式与注意事项，帮助开发者快速集成 Wiki 管理能力。

---

## 接口总览

Wiki 生成模块提供以下六个接口，详见 [Wiki 生成与总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation.md)：

| 接口 | 路径 | 用途 |
|------|------|------|
| 查询生成进度 | `/api/v1/indices/wiki/progress` | 按文档级状态统计知识库内文档数量 |
| 取消生成 | `/api/v1/indices/wiki/cancel` | 中断当前正在进行的 Wiki 生成 |
| 查询目录列表 | `/api/v1/indices/wiki/folders/list` | 逐层查询 Wiki 目录结构 |
| 查询链接图谱 | `/api/v1/indices/wiki/graph` | 查询页面间链接关系与图谱规模 |
| 查询 Wiki 总览 | `/api/v1/indices/wiki/index` | 获取 Wiki 简介与按类型分组的目录条目 |
| 查询统计信息 | `/api/v1/indices/wiki/stats` | 查询页面数、类型分布、链接数与孤立页数 |

---

## 前提条件

- **Endpoint**：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`{workspace_id}` 为业务空间 ID）
- **鉴权**：请求头 `Authorization: Bearer $BAILIAN_API_KEY`
- **Wiki 开启**：除"查询生成进度"外，其余接口均要求知识库已开启 Wiki。开启方式为创建知识库时设置，或通过更新知识库接口开启。

> **注意**：[查询生成进度](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md) 不要求知识库已开启 Wiki——未开启时所有文档落在 `none` 档；而 [取消生成](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md)、目录列表、链接图谱、总览、统计等接口在未开启 Wiki 时会返回 `Index.WikiNotEnabled` 错误。

---

## 公共请求参数

所有接口的请求体中均包含：

| 字段 | 必填 | 类型 | 说明 |
|------|------|------|------|
| `index_id` | 是 | string | 知识库 ID，即创建知识库并导入返回的 `data.pipelineId` |

---

## 各接口关键参数与行为

### 1. 查询生成进度

**POST** `/api/v1/indices/wiki/progress`

仅需 `index_id`，返回六档文档计数：

| 状态 | 含义 |
|------|------|
| `none` | 无需 Wiki 处理（未开启 Wiki 时全部文档在此档） |
| `pending` | 待提交（新导入或取消后的文档） |
| `processing` | 生成中 |
| `cancelling` | 取消中（异步过渡态） |
| `ready` | 生成成功 |
| `failed` | 生成失败（不会自动重试，需手动重新提交） |

六个字段恒有值，无对应文档时为 `0`，只统计导入完成的文档。

### 2. 取消生成

**POST** `/api/v1/indices/wiki/cancel`

仅需 `index_id`。关键行为：

- 返回 `data.accepted: true` 仅代表**已受理**，撤销是异步过程
- 已生成成功的页面原样保留，不改变 Wiki 开启状态
- 重复调用幂等，不会重复撤销同一篇文档
- 取消尚未结束时，提交 Wiki 生成的接口会返回 `Index.WikiCancelInProgress`

用"查询生成进度"观察文档最终落回 `pending`、`ready` 或 `failed`。

### 3. 查询目录列表

**POST** `/api/v1/indices/wiki/folders/list`

| 字段 | 必填 | 类型 | 说明 |
|------|------|------|------|
| `parent_id` | 否 | string | 上级目录 ID，不传或空串表示根目录 |
| `page_types` | 否 | array\<string\> | 按页面类型过滤并统计 `page_count`，可选值：`SUMMARY`、`ENTITY`、`CONCEPT`、`INDEX` |

返回每个子目录的 `folder_id`、`name`、`path`、`depth`、`page_count`、`has_children`。将 `folder_id` 作为下次请求的 `parent_id` 即可逐层展开。拿到目录后可配合"查询 Wiki 页面列表"接口读取具体页面。

### 4. 查询链接图谱

**POST** `/api/v1/indices/wiki/graph`

详见 [查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md)。

| 字段 | 必填 | 类型 | 说明 |
|------|------|------|------|
| `mode` | 否 | string | `OVERVIEW`（全库概览）或 `CENTERED`（以指定页面为中心） |
| `center_slug` | 条件必填 | string | `CENTERED` 模式必填，页面路径标识，最长 255 字节 |
| `depth` | 否 | integer | 扩展层数，仅 `CENTERED` 生效，默认 `1`，范围 1–3 |
| `page_types` | 否 | array\<string\> | 节点类型过滤 |
| `limit` | 否 | integer | 节点数上限，默认 `500`，范围 1–2000 |

返回 `nodes`（含 `slug`、`title`、`page_type`、`link_count`）、`edges`（`source` → `target`）和 `meta`（`total`、`returned`、`truncated`）。

> **注意**：`meta.total` 是知识库中符合筛选条件的页面总数，**不是**本次子图的节点数。当 `truncated` 为 `true` 时，需调大 `limit` 或改用 `CENTERED` 模式缩小范围以获取完整子图。

### 5. 查询 Wiki 总览

**POST** `/api/v1/indices/wiki/index`

| 字段 | 必填 | 类型 | 说明 |
|------|------|------|------|
| `page_types` | 否 | array\<string\> | 要返回的分组类型，默认返回 `SUMMARY`、`ENTITY`、`CONCEPT` 三类 |
| `limit` | 否 | integer | 每个分组最多返回条数，默认 `50`，最大 200 |
| `cursor` | 否 | string | 分页游标，首屏不传，翻页时传回目标分组的 `next_cursor` |

返回 `intro`（简介文本）、`version`（总览页版本号）和 `groups`（按类型分组，每组含 `total`、`items`、`next_cursor`）。各分组独立分页，`next_cursor` 为空串表示该分组已无更多数据。

### 6. 查询统计信息

**POST** `/api/v1/indices/wiki/stats`

仅需 `index_id`，返回：

| 字段 | 说明 |
|------|------|
| `total_pages` | 页面总数 |
| `pages_by_type` | 各类型页面数（`SUMMARY`/`ENTITY`/`CONCEPT`/`INDEX`） |
| `total_links` | 链接总数（各页面链出数之和） |
| `orphan_count` | 孤立页数量（无任何页面链入，不含 `INDEX` 类型） |

尚未生成页面时所有值为 `0`，`pages_by_type` 为空对象。

---

## 页面类型枚举

所有涉及 `page_types` 的接口共用以下四种类型：

| 值 | 含义 |
|----|------|
| `SUMMARY` | 摘要页 |
| `ENTITY` | 实体页 |
| `CONCEPT` | 概念页 |
| `INDEX` | 总览页 |

---

## 公共响应结构

所有接口成功时返回 HTTP 200，响应体结构一致：

```json
{
  "request_id": "...",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": { ... }
}
```

- **判定调用结果以 `success` 字段为准**，`status_code` 是业务状态码，不代表 HTTP 状态码。
- 排查问题时请提供 `request_id`。

---

## 通用错误码

| HTTP 状态码 | 错误码 | 说明 |
|-------------|--------|------|
| 400 | `Index.InvalidParameter` | 参数缺失、非法或越界 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.IndexFrozen` | 知识库已冻结或正在解冻 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
| 400 | `Index.WikiPreconditionNotMet` | 知识库刚创建尚未就绪（仅取消接口） |
| 400 | `Index.WikiFolderNotFound` | 指定目录不存在（仅目录列表接口） |
| 400 | `Index.WikiPageNotFound` | 指定页面不存在（仅图谱接口） |
| 400 | `Index.WikiResourceNotFound` | Wiki 内容不存在 |

通用鉴权与服务开通错误码见 Knowledge API 错误码文档。

---

## 使用示例

以查询生成进度为例：

```bash
curl -X POST "https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/wiki/progress" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "x7k2m9q4zt"}'
```

以 CENTERED 模式查询链接图谱：

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/graph" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "index_id": "x7k2m9q4zt",
    "mode": "CENTERED",
    "center_slug": "concept/rag",
    "depth": 2,
    "limit": 200
  }'
```

---

## 限制与注意事项

1. **失败文档不自动重试**：`failed` 状态的文档需手动通过提交接口重新触发生成。
2. **取消是异步操作**：调用取消接口后需轮询进度接口确认最终状态，取消期间不可提交新的生成任务。
3. **图谱截断**：默认 `limit=500`，大型知识库可能触发截断，注意检查 `meta.truncated`。
4. **总览分页独立**：各 `page_type` 分组各自维护游标，翻页时需传回对应分组的 `next_cursor`。
5. **孤立页不含总览页**：统计接口中 `orphan_count` 排除了 `INDEX` 类型页面。
6. **目录列表的 `page_count` 含下级**：返回的页面数是该目录及其全部下级目录中符合筛选条件的页面总数，而非仅当前目录。

## 来源文档

- [Wiki 生成与总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-generation)
- [查询生成进度](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-progress)
- [取消生成](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-cancel)
- [查询目录列表](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-list-folders.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-folders)
- [查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-graph)
- [查询 Wiki 总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-index)
- [查询统计信息](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-stats)


