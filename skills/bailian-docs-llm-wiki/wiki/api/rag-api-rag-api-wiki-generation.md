# rag api rag api wiki generation

Wiki 生成与总览是百炼 Knowledge API 中围绕知识库 Wiki 的一组接口，覆盖生成进度查询、生成取消，以及目录、总览、链接图谱、规模统计等只读查询。所有接口均为 `POST`，以 `index_id`（创建知识库返回的 `data.pipelineId`）为作用域，返回统一的响应信封。本页汇总各接口的路径、关键参数、调用方式与边界条件，便于快速集成。

## 接口一览

接口分组见 [Wiki 生成与总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation.md)。

| 接口 | 路径 | 作用 | 是否要求已开启 Wiki |
| --- | --- | --- | --- |
| 查询生成进度 | `/api/v1/indices/wiki/progress` | 按文档级状态统计六档文档数 | 否 |
| 取消生成 | `/api/v1/indices/wiki/cancel` | 中断当前这一轮生成 | 是 |
| 查询目录列表 | `/api/v1/indices/wiki/folders/list` | 逐层查询直接子目录 | 是 |
| 查询 Wiki 总览 | `/api/v1/indices/wiki/index` | 简介 + 按页面类型分组的目录 | 是 |
| 查询链接图谱 | `/api/v1/indices/wiki/graph` | 节点、有向连边与规模 | 是 |
| 查询统计信息 | `/api/v1/indices/wiki/stats` | 页面数、类型分布、链接数、孤立页数 | 是 |

Wiki 的开启在「创建知识库并导入」或「更新知识库」时完成；开启后存量文档自动进入待提交（`pending`）。

页面类型枚举统一为：`SUMMARY`（摘要页）、`ENTITY`（实体页）、`CONCEPT`（概念页）、`INDEX`（总览页）。

## 关键参数

### 生成进度与取消

[查询生成进度](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md) 仅需 `index_id`，返回 `data` 中六个恒有值的计数字段（只统计导入完成的文档）：

| 字段 | 含义 |
| --- | --- |
| `none` | 无需 Wiki 处理；未开启 Wiki 的知识库全部文档落在这一档 |
| `pending` | 待提交（新导入文档、被撤销的文档） |
| `processing` | 生成中 |
| `cancelling` | 取消中（中间态） |
| `ready` | 生成成功 |
| `failed` | 生成失败，不会自动重试，需手动重新提交 |

[取消生成](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md) 同样仅需 `index_id`，返回 `data.accepted`（boolean）。语义要点：

- 只代表**已受理**，撤销是异步过程；文档先进入 `cancelling`，最终落到 `pending` / `ready` / `failed`。
- 已生成成功的页面原样保留，不改变知识库的 Wiki 开启状态。
- 幂等：重复调用同样返回受理，不会重复撤销同一篇文档。
- 取消未结束时，提交类接口（按文档状态提交、指定文档提交）会返回 `Index.WikiCancelInProgress`。

### 目录列表

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `index_id` | 是 | 知识库 ID |
| `parent_id` | 否 | 上级目录 ID；不传或空串表示根目录 |
| `page_types` | 否 | 按类型统计 `page_count` 并过滤目录；不传或 `[]` 为全部，重复值去重 |

返回 `folders[]`，元素含 `folder_id`、`parent_id`、`name`、`path`（`/` 连接的完整路径）、`depth`（根的直接子目录为 1）、`page_count`（含全部下级目录）、`has_children`（当前筛选条件下是否还有可展示下级）。只返回**直接子目录**，把 `folder_id` 回传为 `parent_id` 即可逐层展开。详见 [查询目录列表](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-list-folders.md)。

### Wiki 总览

| 参数 | 必填 | 默认 / 范围 |
| --- | --- | --- |
| `index_id` | 是 | — |
| `page_types` | 否 | 不传或 `[]` 时返回 `SUMMARY`、`ENTITY`、`CONCEPT` 三类 |
| `limit` | 否 | 默认 50，最大 200；传 0 或负数按默认值处理 |
| `cursor` | 否 | 首屏不传或空串；翻页原样回传目标分组的 `next_cursor` |

返回 `intro`（未生成总览页时为空串）、`version`（总览页版本号，未生成时为 0）、`groups[]`。每个分组独立统计 `total` 并给出自己的 `next_cursor`（空串表示该分组无更多数据）；条目含 `slug`、`title`、`summary`、`category_path`。`slug` 可直接用于查询 Wiki 页面详情。详见 [查询 Wiki 总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-index.md)。

### 链接图谱

| 参数 | 必填 | 默认 / 范围 |
| --- | --- | --- |
| `index_id` | 是 | — |
| `mode` | 否 | `OVERVIEW`（全库概览）/ `CENTERED`（中心页面周边） |
| `center_slug` | `CENTERED` 时必填 | 最长 255 字节（UTF-8），其他模式忽略 |
| `depth` | 否 | 默认 1，范围 1–3，仅 `CENTERED` 生效 |
| `page_types` | 否 | 节点类型过滤，不传或 `[]` 为全部 |
| `limit` | 否 | 默认 500，范围 1–2000（节点数上限） |

返回 `nodes[]`（`slug`、`title`、`page_type`、`link_count`）、`edges[]`（`source` → `target`，只返回两端都在 `nodes` 中的边）、`meta`（`total` 为符合筛选的全库页面总数、`returned` 为本次节点数、`truncated` 表示是否截断）。详见 [查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md)。

### 统计信息

仅需 `index_id`，返回 `total_pages`（等于 `pages_by_type` 各项之和）、`pages_by_type`（四类计数）、`total_links`（各页面链出数之和）、`orphan_count`（无任何页面链入的页面数，**不含 `INDEX`**）。孤立页可用于补齐页面间引用关系。详见 [查询统计信息](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-stats.md)。

## 使用方式

Endpoint 与鉴权对所有接口一致：

- `BASE_URL` = `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`workspace_id` 为业务空间 ID）
- Header：`Authorization: Bearer $BAILIAN_API_KEY`、`Content-Type: application/json`

```bash
# 1. 观察生成进度
curl -X POST "$BASE_URL/api/v1/indices/wiki/progress" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "x7k2m9q4zt"}'

# 2. 逐层展开目录（根目录 -> 子目录）
curl -X POST "$BASE_URL/api/v1/indices/wiki/folders/list" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id":"x7k2m9q4zt","parent_id":"cbb27b51-5a37-4fc9-9959-17276307a8f9","page_types":["CONCEPT","ENTITY"]}'

# 3. 以某页面为中心展开两层链接图谱
curl -X POST "$BASE_URL/api/v1/indices/wiki/graph" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id":"x7k2m9q4zt","mode":"CENTERED","center_slug":"concept/rag","depth":2,"limit":200}'
```

典型集成流程：

1. 创建/更新知识库时开启 Wiki → 轮询 `progress`，直到 `pending + processing + cancelling` 为 0。
2. 对 `failed` 文档手动重新提交（不会自动重试）。
3. 用 `index` 渲染目录首屏，用 `folders/list` 做树形懒加载，用 `stats` 展示规模，用 `graph` 做关系可视化。
4. 拿到 `slug` 后调用 Wiki 页面详情接口读取正文。

## 限制与注意事项

- **成功判定以 `success` 字段为准**；响应体中的 `status_code` 是业务状态码，不代表 HTTP 状态码。排查问题时提供 `request_id`。
- `folder_id`、`slug`、`cursor` 均为不透明标识，按原样回传，不要自行解析或构造。
- 图谱截断：`meta.truncated` 为 `true` 时说明未覆盖完整图谱，需调大 `limit`（上限 2000）或改用 `CENTERED` 缩小范围；`link_count` 可能大于本次返回的边数。
- `depth` 在非 `CENTERED` 模式下同样会被校验，越界会报错，不要因为"不生效"就传非法值。
- 总览分页：请求只有一个 `cursor`，但各分组有独立 `next_cursor`，多分组同时翻页时需自行管理每个分组的游标推进。

> **注意**：`progress` 不要求知识库已开启 Wiki（未开启时全部文档计入 `none`），而 `cancel`、`folders/list`、`index`、`graph`、`stats` 未开启时直接返回 `Index.WikiNotEnabled`。不要把 `progress` 的可调用性当作 Wiki 已开启的判据。

> **注意**：`index` 接口在 `page_types` 缺省时只返回 `SUMMARY`、`ENTITY`、`CONCEPT` 三类分组，**不含 `INDEX`**；而 `stats` 的 `pages_by_type` 与 `graph` 的默认节点范围包含总览页。因此"总览分组条目数"与"统计页面总数"口径不同，需要总览页分组时必须显式传 `page_types: ["INDEX"]`。

> **注意**：[查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md) 的 `CENTERED` 响应示例中 `limit=200`、`returned=2` 却给出 `truncated=true`，与正文"节点数达到 `limit` 时截断"的描述不一致。实现时请以 `meta.truncated` 的实际语义为准，不要依赖示例数值推断截断阈值。

> **注意**：空结果的表示方式不统一——`progress` 的六个字段恒有值（无文档为 `0`），`folders`/`nodes`/`edges`/`groups` 无数据时为 `[]`，而 `stats` 在尚未生成页面时 `pages_by_type` 返回空对象 `{}` 而非四类补零。解析 `pages_by_type` 时需做缺键兜底。

### 错误码

各接口共通：`Index.InvalidParameter`（参数缺失/非法/越界，按 `message` 定位字段）、`Index.IndexNotExist`（知识库不存在或不在当前业务空间）。此外：

| 错误码 | 出现接口 |
| --- | --- |
| `Index.IndexFrozen`（已冻结或正在解冻） | `folders/list`、`index`、`graph`、`stats` |
| `Index.WikiNotEnabled` | `cancel`、`folders/list`、`index`、`graph`、`stats` |
| `Index.WikiPreconditionNotMet`（知识库刚创建尚未就绪，稍后重试） | `cancel` |
| `Index.WikiFolderNotFound`（`parent_id` 不存在） | `folders/list` |
| `Index.WikiPageNotFound`（`center_slug` 不存在） | `graph` |
| `Index.WikiResourceNotFound` | `folders/list`、`index`、`graph`、`stats` |

以上均为 HTTP 400；通用鉴权与服务开通错误码见 Knowledge API 错误码文档。

## 来源文档

- [查询生成进度](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-progress)
- [Wiki 生成与总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-generation)
- [查询目录列表](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-list-folders.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-folders)
- [取消生成](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-cancel)
- [查询 Wiki 总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-index)
- [查询统计信息](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-stats)
- [查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-graph)


