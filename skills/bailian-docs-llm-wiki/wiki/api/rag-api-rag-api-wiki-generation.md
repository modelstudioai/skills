# rag api rag api wiki generation

百炼知识库的 Wiki 生成 API 提供了一组围绕「文档级 Wiki 生成」的管理与查询接口，覆盖生成进度统计、取消生成、目录浏览、总览首屏、规模统计和链接图谱六个能力。所有接口均为 `POST`，以知识库 ID（`index_id`）为入口，适合在自建控制台或 Agent 中渲染知识库的结构化视图。本文汇总各接口的路径、关键参数与调用约束，便于快速集成。

## 前提与通用约定

- **Endpoint**：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，`{workspace_id}` 为业务空间 ID。
- **鉴权**：请求头 `Authorization: Bearer $BAILIAN_API_KEY`，`Content-Type: application/json`。
- **`index_id`**：即创建知识库并导入接口返回的 `data.pipelineId`。
- **Wiki 开启**：除「查询生成进度」外，其余接口均要求知识库已开启 Wiki。可在创建知识库时开启，存量知识库通过更新知识库接口开启；开启后存量文档自动进入待提交状态。
- **成功判定**：以响应体的 `success` 字段为准；`status_code` 是业务状态码，不代表 HTTP 传输层状态码。排查问题时请提供 `request_id`。

接口清单见 [Wiki 生成与总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation.md)。

## 接口一览

| 功能 | 路径 | 是否要求已开启 Wiki |
| --- | --- | --- |
| 查询生成进度 | `/api/v1/indices/wiki/progress` | 否 |
| 取消生成 | `/api/v1/indices/wiki/cancel` | 是 |
| 查询目录列表 | `/api/v1/indices/wiki/folders/list` | 是 |
| 查询 Wiki 总览 | `/api/v1/indices/wiki/index` | 是 |
| 查询统计信息 | `/api/v1/indices/wiki/stats` | 是 |
| 查询链接图谱 | `/api/v1/indices/wiki/graph` | 是 |

页面类型枚举贯穿多个接口：摘要页 `SUMMARY`、实体页 `ENTITY`、概念页 `CONCEPT`、总览页 `INDEX`。

## 生成生命周期管理

### 查询生成进度

按文档级状态统计知识库内的文档数量，只统计导入完成的文档。详见 [查询生成进度](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md)。

请求体仅需 `index_id`。响应 `data` 恒含六档计数（无对应文档时为 `0`）：

| 档位 | 含义 |
| --- | --- |
| `none` | 无需 Wiki 处理；未开启 Wiki 的知识库全部落此档 |
| `pending` | 待提交；新导入文档与被撤销的文档都在此档 |
| `processing` | 生成中 |
| `cancelling` | 取消中；取消受理后先进此档，再落到 pending / ready / failed |
| `ready` | 生成成功 |
| `failed` | 生成失败；**不会再次自动生成，需手动重新提交** |

> **注意**：本接口不要求知识库已开启 Wiki，未开启时文档全部计入 `none`；而取消、目录、总览、统计、图谱等接口在未开启时会返回 `Index.WikiNotEnabled`。集成时不要假设「能查进度」就等于「Wiki 已开启」。

### 取消生成

中断当前这一轮正在进行的 Wiki 生成，把生成中的文档从本轮撤下。已生成成功的页面原样保留，且不改变知识库的 Wiki 开启状态。详见 [取消生成](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md)。

- 请求体仅需 `index_id`，响应 `data.accepted` 为 `true` 表示**已受理**。
- 撤销是异步过程：返回只代表受理，不返回撤销条数。文档先处于 `cancelling`，最终落回 `pending` / `ready` / `failed`，需用查询生成进度观察最终状态。
- 重复调用同样返回受理，不会重复撤销同一篇文档。
- 取消尚未结束时，提交类接口（按文档状态提交、指定文档提交）会返回 `Index.WikiCancelInProgress`。

## 结构与内容查询

### 查询目录列表

逐层展开 Wiki 目录树。详见 [查询目录列表](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-list-folders.md)。

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `index_id` | 是 | 知识库 ID |
| `parent_id` | 否 | 上级目录 ID；不传或空串表示根目录 |
| `page_types` | 否 | 按类型统计 `page_count` 并过滤目录；不传或 `[]` 为全部类型 |

返回每个直接子目录的 `folder_id`、`name`、`path`（各级以 `/` 连接）、`depth`（根的直接子目录为 1）、`page_count`（含全部下级、符合筛选的页面总数）、`has_children`。把返回的 `folder_id` 作为下次请求的 `parent_id` 即可逐层下钻；拿到目录后可用「查询 Wiki 页面列表」按目录读取页面。

### 查询 Wiki 总览

返回 Wiki 简介与按页面类型分组的目录条目，适合渲染目录首屏。详见 [查询 Wiki 总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-index.md)。

| 参数 | 必填 | 默认 / 范围 | 说明 |
| --- | --- | --- | --- |
| `index_id` | 是 | — | 知识库 ID |
| `page_types` | 否 | 默认 `SUMMARY`/`ENTITY`/`CONCEPT` | 要返回的分组，去重 |
| `limit` | 否 | 默认 `50`，最大 `200` | 每分组本次最多条数；传 0 或负数按默认处理 |
| `cursor` | 否 | 首屏空串 | 分页游标 |

响应含 `intro`（简介，未生成总览页时为空串）、`version`（总览页版本号，未生成时为 `0`）、`groups`。每个分组独立统计 `total`（该类型页面总数，非本次条数）并给出自己的 `next_cursor`（空串表示无更多）。翻页时把目标分组的 `next_cursor` 原样传回 `cursor`。条目的 `slug` 可直接用于查询 Wiki 页面详情。

> **注意**：不传 `page_types` 时默认只返回 `SUMMARY`、`ENTITY`、`CONCEPT` 三类，**不含 `INDEX`（总览页）**。若需要总览页分组，须显式在 `page_types` 中传入 `INDEX`。

### 查询统计信息

返回 Wiki 规模统计。详见 [查询统计信息](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-stats.md)。请求体仅需 `index_id`，响应 `data`：

- `total_pages`：页面总数，等于 `pages_by_type` 各项之和。
- `pages_by_type`：各类型页面数（`SUMMARY`/`ENTITY`/`CONCEPT`/`INDEX`）。
- `total_links`：链接总数，等于各页面链出数之和。
- `orphan_count`：孤立页数量，即无任何页面链入的页面数，**不含 `INDEX` 类型**。可据此补充页面间引用关系。

尚未生成页面时各计数为 `0`，`pages_by_type` 为 `{}`。

### 查询链接图谱

返回页面间的有向链接关系与规模统计。详见 [查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md)。

| 参数 | 必填 | 默认 / 范围 | 说明 |
| --- | --- | --- | --- |
| `index_id` | 是 | — | 知识库 ID |
| `mode` | 否 | `OVERVIEW` / `CENTERED` | 全库概览 / 中心周边 |
| `center_slug` | 条件必填 | 最长 255 字节(UTF-8) | `CENTERED` 时必填，其他模式忽略 |
| `depth` | 否 | 默认 `1`，范围 1–3 | 仅 `CENTERED` 生效，但其他模式下取值同样校验，越界报错 |
| `page_types` | 否 | 不传/`[]` 为全部 | 只保留这些类型节点，去重 |
| `limit` | 否 | 默认 `500`，范围 1–2000 | 节点数上限 |

响应 `data` 含 `nodes`（`slug`/`title`/`page_type`/`link_count`）、`edges`（`source` 链向 `target`，只返回两端都在 `nodes` 中的连边）、`meta`（`total` 为符合筛选的全库页面总数、`returned` 为本次节点数、`truncated` 为是否截断）。

- 节点 `link_count` 是链入+链出之和，可能大于本次返回的连边数。
- 达到 `limit` 时 `meta.truncated` 为 `true`；需要完整子图时调大 `limit` 或改用 `CENTERED` 缩小范围。
- 节点 `slug` 可直接用于查询 Wiki 页面详情。

## 错误码

各接口共享通用错误码，另有接口特有项：

| 错误码 | 触发场景 |
| --- | --- |
| `Index.InvalidParameter` | 参数缺失、非法或越界，按 `message` 定位字段 |
| `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| `Index.IndexFrozen` | 知识库已冻结或正在解冻（目录/总览/统计/图谱） |
| `Index.WikiNotEnabled` | 知识库未开启 Wiki（除进度外的接口） |
| `Index.WikiPreconditionNotMet` | 知识库刚创建、尚未就绪，稍后重试（取消接口） |
| `Index.WikiFolderNotFound` | `parent_id` 指定目录不存在（目录接口） |
| `Index.WikiPageNotFound` | `center_slug` 对应页面不存在（图谱接口） |
| `Index.WikiResourceNotFound` | 查询的 Wiki 内容不存在，原因见 `message` |

通用鉴权与服务开通错误码参见 Knowledge API 错误码文档。

## 集成建议

1. **开启检查**：先用查询生成进度确认文档分布，`none` 占满通常意味着 Wiki 未开启，需先通过更新知识库开启。
2. **轮询进度**：提交生成后轮询 `processing` / `pending`，直到归零；对 `failed` 文档需手动重新提交，不会自动重试。
3. **取消后等待**：取消返回受理不代表完成，须等 `cancelling` 归零后再发起新的提交，否则会命中 `Index.WikiCancelInProgress`。
4. **首屏渲染**：目录首屏用总览接口，深度浏览用目录列表逐层展开，关系可视化用图谱接口并注意 `truncated` 标志。

## 来源文档

- [Wiki 生成与总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-generation)
- [查询生成进度](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-progress)
- [取消生成](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-cancel)
- [查询目录列表](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-list-folders.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-folders)
- [查询 Wiki 总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-index)
- [查询统计信息](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-stats)
- [查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-graph)


