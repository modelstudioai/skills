# rag api rag api wiki generation

本页汇总百炼 Knowledge API 中「Wiki 生成与总览」相关的 6 个接口，覆盖生成进度统计、生成取消，以及 Wiki 目录、总览、链接图谱与规模统计的查询。所有接口均为 `POST`，以 `index_id`（知识库 ID）为核心入参，返回统一的响应包装结构。接口清单见 [Wiki 生成与总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation.md)。

## 接口一览

| 功能 | 路径 | 是否要求已开启 Wiki |
| --- | --- | --- |
| [查询生成进度](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md) | `/api/v1/indices/wiki/progress` | 否 |
| [取消生成](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md) | `/api/v1/indices/wiki/cancel` | 是 |
| [查询目录列表](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-list-folders.md) | `/api/v1/indices/wiki/folders/list` | 是 |
| [查询 Wiki 总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-index.md) | `/api/v1/indices/wiki/index` | 是 |
| [查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md) | `/api/v1/indices/wiki/graph` | 是 |
| [查询统计信息](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-stats.md) | `/api/v1/indices/wiki/stats` | 是 |

Wiki 的开启在「创建知识库并导入」或「更新知识库」时完成；开启后存量文档自动进入 `pending`（待提交）。

> **注意**：只有 `progress` 不要求开启 Wiki——未开启的知识库其文档全部计入 `none` 档；其余 5 个接口在未开启时返回 `Index.WikiNotEnabled`。

## 通用约定

- Endpoint：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，`{workspace_id}` 为业务空间 ID。
- 鉴权：`Authorization: Bearer $BAILIAN_API_KEY`，`Content-Type: application/json`。
- `index_id` 取「创建知识库并导入」返回的 `data.pipelineId`。
- 响应包装字段：`request_id`、`code`（成功为 `Success`）、`status_code`（业务码，**非** HTTP 状态码）、`success`（判定调用结果以此为准）、`message`、`status`（`SUCCESS` / `ERROR`）、`data`。
- 页面类型枚举：`SUMMARY`（摘要页）、`ENTITY`（实体页）、`CONCEPT`（概念页）、`INDEX`（总览页）。`page_types` 传 `[]` 或不传表示全部，重复值自动去重。

## 关键参数

### progress / cancel / stats

仅 `index_id`（必填，string）。

### folders/list

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `index_id` | 是 | 知识库 ID |
| `parent_id` | 否 | 上级目录 ID，取自本接口返回的 `folder_id`；不传或空串表示根目录 |
| `page_types` | 否 | 按类型统计 `page_count` 并过滤目录，无匹配页面的非空目录不返回 |

返回 `folders[]`：`folder_id`、`parent_id`、`name`、`path`（如 `技术/检索`）、`depth`（根的直接子目录为 1）、`page_count`（含全部下级目录）、`has_children`。只返回**直接子目录**，需逐层展开。

### index（总览）

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `index_id` | 是 | 知识库 ID |
| `page_types` | 否 | 默认返回 `SUMMARY`、`ENTITY`、`CONCEPT` 三类分组 |
| `limit` | 否 | 每个分组本次最多条数，默认 `50`，最大 `200`；传 0 或负数按默认处理 |
| `cursor` | 否 | 分页游标，首屏不传；翻页原样回传目标分组的 `next_cursor` |

返回 `intro`（未生成总览页时为空串）、`version`（总览页版本号，未生成时为 0）、`groups[]`（`page_type`、`total`、`items[]`、`next_cursor`）。`items` 含 `slug`、`title`、`summary`、`category_path`。

> **注意**：`index` 的默认分组**不含** `INDEX`，需要总览页条目时必须显式传 `page_types: ["INDEX"]`。各分组独立统计 `total` 并各自给出 `next_cursor`，`next_cursor` 为空串表示该分组已无更多数据。

### graph（链接图谱）

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `index_id` | 是 | 知识库 ID |
| `mode` | 否 | `OVERVIEW` 全库概览 / `CENTERED` 中心扩散 |
| `center_slug` | 条件必填 | `CENTERED` 时必填，其他模式忽略；最长 255 字节（UTF-8） |
| `depth` | 否 | 扩散层数，默认 `1`，范围 1–3，仅 `CENTERED` 生效 |
| `page_types` | 否 | 节点类型过滤 |
| `limit` | 否 | 节点数上限，默认 `500`，范围 1–2000 |

返回 `nodes[]`（`slug`、`title`、`page_type`、`link_count`）、`edges[]`（`source` → `target`，仅返回两端都在 `nodes` 中的边）、`meta`（`total` 为全库符合筛选的页面总数、`returned`、`truncated`）。

> **注意**：`depth` 即使在 `OVERVIEW` 模式下也会做取值校验，越界（非 1–3）会报 `Index.InvalidParameter`；原文未明确给出 `mode` 的默认值，但省略 `mode` 的示例按全库概览返回。另外 `CENTERED` 示例中 `limit=200`、`returned=2` 却 `truncated=true`，与「达到 limit 才截断」的描述不一致，实现时请以 `meta.truncated` 字段为准，不要用 `returned == limit` 自行推断。

### stats

返回 `total_pages`、`pages_by_type`（各类型页面数）、`total_links`（各页面链出数之和）、`orphan_count`（无任何页面链入的页面数，**不含** `INDEX`）。

> **注意**：`stats` 在尚未生成页面时 `pages_by_type` 返回 `{}`（键缺失），而 `progress` 的六档计数恒有值。解析 `pages_by_type` 时不要假设四个类型键一定存在。

## 使用方式

### 1. 轮询生成进度

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/progress" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "x7k2m9q4zt"}'
```

`data` 为六档文档数（只统计导入完成的文档）：

| 档位 | 含义 |
| --- | --- |
| `none` | 无需 Wiki 处理；未开启 Wiki 时全部文档在此档 |
| `pending` | 待提交；新导入文档与被撤销的文档回到此档 |
| `processing` | 生成中 |
| `cancelling` | 取消中，最终落到 `pending` / `ready` / `failed` |
| `ready` | 生成成功 |
| `failed` | 生成失败，**不会自动重试**，需手动重新提交 |

判定整库完成：`pending + processing + cancelling == 0`。

### 2. 取消本轮生成

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/cancel" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "x7k2m9q4zt"}'
```

返回 `data.accepted: true` 仅代表**已受理**，撤销是异步过程，不返回撤销条数。已生成成功的页面原样保留，知识库的 Wiki 开启状态不变。重复调用同样返回受理，不会重复撤销同一篇文档。取消未结束时调用「按文档状态提交 Wiki 生成」或「指定文档提交 Wiki 生成」会返回 `Index.WikiCancelInProgress`，需用 `progress` 观察 `cancelling` 归零后再提交。

### 3. 渲染目录首屏与逐层浏览

典型顺序：`index`（简介 + 按类型分组的条目）→ `folders/list`（逐层展开目录）→ 用 `folder_id` 调「查询 Wiki 页面列表」→ 用 `slug` 调「查询 Wiki 页面详情」。

```bash
# 根目录下的子目录
curl -X POST "$BASE_URL/api/v1/indices/wiki/folders/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "x7k2m9q4zt"}'

# 按类型统计下级目录
curl -X POST "$BASE_URL/api/v1/indices/wiki/folders/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id":"x7k2m9q4zt","parent_id":"cbb27b51-5a37-4fc9-9959-17276307a8f9","page_types":["CONCEPT","ENTITY"]}'
```

`folder_id` 是不透明标识，按原样回传，不要自行解析或拼接。

### 4. 图谱可视化

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/graph" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id":"x7k2m9q4zt","mode":"CENTERED","center_slug":"concept/rag","depth":2,"limit":200}'
```

`meta.truncated` 为 `true` 时说明未覆盖完整图谱：调大 `limit`（上限 2000）或改用 `CENTERED` 缩小范围。节点 `link_count` 是链入 + 链出之和，可能大于本次返回的边数。

### 5. 质量巡检

用 `stats` 的 `orphan_count` 定位孤立页（无链入），据此补充页面间引用关系；`total_pages` 应等于 `pages_by_type` 各项之和，可用于一致性校验。

## 限制与注意事项

- **分页上限**：`index.limit` 最大 200（默认 50）；`graph.limit` 范围 1–2000（默认 500）；`graph.depth` 范围 1–3。
- **游标语义**：`index` 各分组按同一 `cursor` 推进但各自返回 `next_cursor`，翻页时只回传目标分组的游标；空串即终止。`total` 是该类型页面总数，不是本页条数。
- **图谱截断**：`graph` 只返回两端都在 `nodes` 内的边，截断后边集必然不完整，不要据此计算全库链接数——全库链接数请用 `stats.total_links`。
- **失败文档**：`failed` 档文档不会被自动重新生成，必须手动重新提交。
- **取消幂等但异步**：`accepted` 不等于撤销完成；提交接口在取消期间会被拒绝。
- **成功判定**：以响应体 `success` 为准，`status_code` 是业务码而非 HTTP 状态码。

### 错误码

各接口共有的错误码（HTTP 400）：

| 错误码 | 说明 | 涉及接口 |
| --- | --- | --- |
| `Index.InvalidParameter` | 参数缺失、非法或越界，按 `message` 定位字段 | 全部 |
| `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 | 全部 |
| `Index.WikiNotEnabled` | 知识库未开启 Wiki | 除 `progress` 外全部 |
| `Index.IndexFrozen` | 知识库已冻结或正在解冻 | `folders/list`、`index`、`graph`、`stats` |
| `Index.WikiResourceNotFound` | 查询的 Wiki 内容不存在，原因见 `message` | `folders/list`、`index`、`graph`、`stats` |
| `Index.WikiPreconditionNotMet` | 知识库刚创建、尚未就绪，稍后重试 | `cancel` |
| `Index.WikiFolderNotFound` | `parent_id` 指定的目录不存在 | `folders/list` |
| `Index.WikiPageNotFound` | `center_slug` 对应的页面不存在 | `graph` |

> **注意**：`progress` 与 `cancel` 的错误码表中未列出 `Index.IndexFrozen`，而查询类接口均列出；冻结场景下这两个接口的行为原文未说明，建议按可能失败处理并做重试。通用鉴权与服务开通错误码见 Knowledge API 错误码文档。

## 来源文档

- [Wiki 生成与总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-generation)
- [查询生成进度](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-progress)
- [取消生成](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-cancel)
- [查询目录列表](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-list-folders.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-folders)
- [查询 Wiki 总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-index)
- [查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-graph)
- [查询统计信息](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-stats)


