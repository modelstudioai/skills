# rag api rag api wiki generation

Wiki 生成相关 API 用于管理知识库的 Wiki 自动生成流程，包括查询生成进度、取消生成、浏览目录结构、查看链接图谱和统计信息。所有接口均为 POST 方法，需先完成 Endpoint 与鉴权配置，并通过创建或更新知识库开启 Wiki 功能。本文汇总各接口的核心参数、调用方式与注意事项，帮助开发者快速集成。

## 接口总览

| 接口 | 路径 | 用途 |
|------|------|------|
| [查询生成进度](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md) | `/api/v1/indices/wiki/progress` | 按文档级状态统计知识库内文档数量 |
| [取消生成](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md) | `/api/v1/indices/wiki/cancel` | 中断当前正在进行的 Wiki 生成 |
| [查询目录列表](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-list-folders.md) | `/api/v1/indices/wiki/folders/list` | 逐层查询 Wiki 目录结构 |
| [查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md) | `/api/v1/indices/wiki/graph` | 查询页面间链接关系与图谱规模 |
| [查询 Wiki 总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-index.md) | `/api/v1/indices/wiki/index` | 获取 Wiki 简介与按类型分组的目录条目 |
| [查询统计信息](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-stats.md) | `/api/v1/indices/wiki/stats` | 查询页面数、类型分布、链接数与孤立页数 |

## 前提条件

- **Endpoint**：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`workspace_id` 为业务空间 ID）
- **鉴权**：请求头 `Authorization: Bearer $BAILIAN_API_KEY`
- **Wiki 开启**：除「查询生成进度」外，其余接口均要求知识库已开启 Wiki。开启方式为创建知识库时设置或通过更新知识库接口启用。

> **注意**：[查询生成进度](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md) 不要求知识库已开启 Wiki——未开启时所有文档落在 `none` 档；而目录列表、总览、统计、图谱、取消等接口在未开启时会返回 `Index.WikiNotEnabled` 错误。

## 关键参数说明

### 公共参数

所有接口均需传入 `index_id`（string），即创建知识库返回的 `data.pipelineId`。

### 页面类型枚举

多个接口支持 `page_types` 过滤，取值如下：

| 值 | 含义 |
|----|------|
| `SUMMARY` | 摘要页 |
| `ENTITY` | 实体页 |
| `CONCEPT` | 概念页 |
| `INDEX` | 总览页 |

不传或传空数组表示全部类型，重复取值自动去重。

### 查询生成进度 — 响应状态档位

`data` 中六个字段恒有值（无对应文档时为 0）：

| 字段 | 含义 |
|------|------|
| `none` | 无需 Wiki 处理（未开启 Wiki 时全部落此档） |
| `pending` | 待提交（新导入或被撤销的文档） |
| `processing` | 生成中 |
| `cancelling` | 取消中（异步过渡态） |
| `ready` | 生成成功 |
| `failed` | 生成失败（不会自动重试，需手动重新提交） |

### 查询链接图谱 — 模式与分页

| 参数 | 说明 |
|------|------|
| `mode` | `OVERVIEW`（全库概览，默认）或 `CENTERED`（以指定页面为中心） |
| `center_slug` | CENTERED 模式必填，最长 255 字节 |
| `depth` | 扩展层数，仅 CENTERED 生效，范围 1–3，默认 1 |
| `limit` | 节点数上限，范围 1–2000，默认 500 |

当节点数达到 `limit` 时 `meta.truncated` 为 `true`，需调大 limit 或改用 CENTERED 模式。

### 查询 Wiki 总览 — 分组分页

- `limit`：每个分组最多返回条数，默认 50，最大 200
- `cursor`：分页游标，各分组独立维护 `next_cursor`，为空串表示无更多数据
- 不传 `page_types` 时默认返回 SUMMARY、ENTITY、CONCEPT 三类分组（不含 INDEX）

### 查询目录列表 — 逐层展开

- `parent_id`：不传或空串查根目录；将返回的 `folder_id` 作为下次请求的 `parent_id` 即可逐层展开
- 返回的 `has_children` 标识是否还有下级目录，`page_count` 包含该目录及全部下级目录的页面总数

## 使用示例

### 查询生成进度

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/progress" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "x7k2m9q4zt"}'
```

### 取消生成

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/cancel" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "x7k2m9q4zt"}'
```

返回 `data.accepted: true` 仅代表受理，撤销为异步过程。用查询生成进度接口观察最终状态。

### 以页面为中心查询图谱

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

## 限制与注意事项

1. **取消是异步的**：[取消生成](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md) 返回成功仅表示受理。取消期间文档处于 `cancelling` 状态，此时调用提交 Wiki 生成接口会返回 `Index.WikiCancelInProgress`。重复调用取消不会重复撤销同一篇文档。

2. **失败文档不自动重试**：`failed` 状态的文档不会被再次自动生成，需通过提交接口手动重新提交。

3. **图谱截断**：[查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md) 默认最多返回 500 个节点。`meta.truncated` 为 `true` 时应调大 `limit`（最大 2000）或使用 CENTERED 模式缩小范围。图谱只返回两端都在 nodes 中的连边。

4. **孤立页统计**：统计接口中的 `orphan_count` 不含 INDEX 类型页面，仅统计没有任何页面链入的非总览页。

5. **通用错误码**：所有接口共享 `Index.InvalidParameter`（参数非法）和 `Index.IndexNotExist`（知识库不存在）。已开启 Wiki 的接口还可能返回 `Index.IndexFrozen`（知识库冻结）和 `Index.WikiNotEnabled`（未开启 Wiki）。完整错误码参见 Knowledge API 错误码文档。

6. **响应判定**：以 `success` 字段为准判断调用结果，`status_code` 为业务状态码而非 HTTP 状态码。排查问题时提供 `request_id`。

## 来源文档

- [Wiki 生成与总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-generation)
- [查询生成进度](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-progress)
- [查询目录列表](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-list-folders.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-folders)
- [查询 Wiki 总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-index)
- [查询统计信息](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-stats)
- [取消生成](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-cancel)
- [查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-graph)


