# rag api rag api wiki generation

Wiki 生成相关 API 用于管理知识库的 Wiki 生成过程并读取生成结果，包括查询生成进度、取消生成，以及查询目录、总览、链接图谱和规模统计。所有接口均为 `POST`，请求体统一以 `index_id`（即创建知识库返回的 `data.pipelineId`）定位知识库。本页汇总各接口的路径、关键参数、调用方式与需要注意的行为差异。

## 接口一览

| 功能 | 路径 | 说明 |
| --- | --- | --- |
| 查询生成进度 | `/api/v1/indices/wiki/progress` | 按文档级状态统计六档文档数 |
| 取消生成 | `/api/v1/indices/wiki/cancel` | 中断本轮生成，异步撤销 |
| 查询目录列表 | `/api/v1/indices/wiki/folders/list` | 逐层查询直接子目录 |
| 查询 Wiki 总览 | `/api/v1/indices/wiki/index` | 简介 + 按页面类型分组的目录条目 |
| 查询链接图谱 | `/api/v1/indices/wiki/graph` | 页面节点、有向连边与规模 |
| 查询统计信息 | `/api/v1/indices/wiki/stats` | 页面数、类型分布、链接数、孤立页数 |

接口清单见 [Wiki 生成与总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation.md)。

页面类型枚举在所有接口中一致：`SUMMARY`（摘要页）、`ENTITY`（实体页）、`CONCEPT`（概念页）、`INDEX`（总览页）。

## 前提与鉴权

- Endpoint：`https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，`{workspace_id}` 为业务空间 ID。
- 请求头：`Authorization: Bearer $BAILIAN_API_KEY`、`Content-Type: application/json`。
- 除查询生成进度外，其余接口要求知识库已开启 Wiki（创建知识库时开启，或对存量知识库调用更新知识库开启）。开启后存量文档自动进入待提交状态。

> **注意**：[查询生成进度](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md) 明确不要求已开启 Wiki，未开启时文档全部计入 `none`；其他接口未开启会返回 `Index.WikiNotEnabled`。因此可用 progress 做开启前的探测。

## 关键参数

### 生成进度与取消

两者请求体只有 `index_id`（必填，string）。

progress 返回 `data` 中六个恒有值的计数字段（只统计导入完成的文档）：

| 字段 | 含义 |
| --- | --- |
| `none` | 无需 Wiki 处理（未开启 Wiki 时全部落此档） |
| `pending` | 待提交（新导入文档、被撤销的文档） |
| `processing` | 生成中 |
| `cancelling` | 取消中（受理后过渡态） |
| `ready` | 生成成功 |
| `failed` | 生成失败，不会自动重试，需手动重新提交 |

cancel 返回 `data.accepted`（boolean），仅表示受理，不返回撤销条数。

### 目录列表

| 字段 | 必填 | 类型 | 说明 |
| --- | --- | --- | --- |
| `index_id` | 是 | string | 知识库 ID |
| `parent_id` | 否 | string | 上级目录 ID，不传或空串表示根目录 |
| `page_types` | 否 | array\<string\> | 按类型统计 `page_count` 并过滤目录，无匹配页面的非空目录不返回 |

返回 `folders[]`，元素含 `folder_id`、`parent_id`、`name`、`path`（以 `/` 连接）、`depth`（根的直接子目录为 1）、`page_count`（含全部下级目录）、`has_children`。详见 [查询目录列表](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-list-folders.md)。

### Wiki 总览

| 字段 | 必填 | 类型 | 默认 / 范围 |
| --- | --- | --- | --- |
| `index_id` | 是 | string | — |
| `page_types` | 否 | array\<string\> | 不传或 `[]` 时返回 `SUMMARY`/`ENTITY`/`CONCEPT` 三组 |
| `limit` | 否 | integer | 默认 50，最大 200；传 0 或负数按默认处理 |
| `cursor` | 否 | string | 首屏不传或空串，翻页原样回传目标分组的 `next_cursor` |

返回 `intro`（未生成总览页时为空串）、`version`（总览页版本号，未生成时为 0）、`groups[]`（`page_type`、`total`、`items[]`、`next_cursor`）。`items` 含 `slug`、`title`、`summary`、`category_path`。各分组独立统计 `total` 与 `next_cursor`，`next_cursor` 为空串表示该组无更多数据。见 [查询 Wiki 总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-index.md)。

> **注意**：默认分组不含 `INDEX`，需要总览页条目时必须显式传 `page_types: ["INDEX"]`。`version` 是总览页版本，不是目录条目版本。

### 链接图谱

| 字段 | 必填 | 类型 | 默认 / 范围 |
| --- | --- | --- | --- |
| `index_id` | 是 | string | — |
| `mode` | 否 | string | `OVERVIEW`（全库概览）/ `CENTERED`（中心页周边） |
| `center_slug` | 否 | string | `CENTERED` 时必填，最长 255 字节（UTF-8），其他模式忽略 |
| `depth` | 否 | integer | 默认 1，范围 1–3，仅 `CENTERED` 生效 |
| `page_types` | 否 | array\<string\> | 节点类型过滤，不传或 `[]` 为全部 |
| `limit` | 否 | integer | 默认 500，范围 1–2000，节点数上限 |

返回 `nodes[]`（`slug`、`title`、`page_type`、`link_count`）、`edges[]`（`source` → `target`，只返回两端都在 `nodes` 中的边）、`meta`（`total` 为符合筛选的全库页面数、`returned`、`truncated`）。`link_count` 是链入+链出之和，可能大于本次返回的边数。见 [查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md)。

> **注意**：`depth` 在非 `CENTERED` 模式下同样参与校验，越界会报 `Index.InvalidParameter`，不要因为"不生效"而传非法值。另外该文档的 `CENTERED` 示例中 `limit=200`、`returned=2` 却给出 `truncated: true`，与"节点数达到 limit 才截断"的说明不一致，示例数据仅供参考，判定截断请以 `meta.truncated` 的实际返回为准。

### 统计信息

请求体只有 `index_id`。返回 `total_pages`（等于 `pages_by_type` 各项之和）、`pages_by_type`（四类页面数）、`total_links`（各页面链出数之和）、`orphan_count`（无任何页面链入的页面数，不含 `INDEX`）。见 [查询统计信息](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-stats.md)。

> **注意**：尚未生成页面时 `pages_by_type` 返回空对象 `{}`，而不是四个字段为 0，客户端解析需做空值兜底；这与 progress 的"六字段恒有值"约定不同。

## 使用方式

### 通用响应结构

所有接口成功返回 HTTP 200，响应体包含 `request_id`、`code`（成功为 `Success`）、`status_code`（业务状态码，非 HTTP 状态码）、`message`、`status`（`SUCCESS`/`ERROR`）、`success`、`data`。**判定调用结果以 `success` 字段为准**，排查问题时提供 `request_id`。

### 典型流程

1. 开启 Wiki 后调用 progress，观察 `pending` / `processing` / `ready` / `failed`。
2. 需要中止时调用 cancel，随后继续轮询 progress，直到 `cancelling` 归零。
3. 生成完成后用 stats 看规模、folders/list 逐层展开目录、index 渲染目录首屏、graph 展示引用关系。
4. 拿到 `folder_id` 后按目录读取页面列表；拿到 `slug` 后查询页面详情。

### 请求示例

查询生成进度：

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/progress" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "x7k2m9q4zt"}'
```

取消本轮生成：

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/cancel" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"index_id": "x7k2m9q4zt"}'
```

以某页面为中心展开两层图谱：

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

### 取消语义

- 取消是**异步**过程：接口返回仅代表受理，文档先进入 `cancelling`，最终落回 `pending`、`ready` 或 `failed`。
- 已生成成功的页面原样保留；取消不改变知识库的 Wiki 开启状态。
- 重复调用同样返回受理，不会重复撤销同一篇文档。
- 取消尚未结束时，"按文档状态提交 Wiki 生成"与"指定文档提交 Wiki 生成"会返回 `Index.WikiCancelInProgress`。
- `failed` 的文档不会自动重新生成，需手动重新提交。

详见 [取消生成](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md)。

### 分页与截断

- 目录列表无分页，只返回直接子目录，需用 `folder_id` 作为下次 `parent_id` 逐层展开。
- 总览接口按分组独立翻页，`limit` 上限 200；不要把不同分组的 `next_cursor` 混用。
- 图谱 `limit` 上限 2000，`truncated=true` 时调大 `limit` 或改用 `CENTERED` + 较小 `depth` 缩小范围。
- `folder_id` 是不透明标识，按原样回传，不要自行解析或拼接。

### 错误码

各接口共有的错误码（HTTP 400）：

| 错误码 | 说明 |
| --- | --- |
| `Index.InvalidParameter` | 参数缺失、非法或越界，按 `message` 定位字段 |
| `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| `Index.WikiNotEnabled` | 知识库未开启 Wiki（progress 除外） |
| `Index.IndexFrozen` | 知识库已冻结或正在解冻 |
| `Index.WikiResourceNotFound` | 查询的 Wiki 内容不存在，原因见 `message` |

接口特有：`Index.WikiPreconditionNotMet`（cancel，知识库刚创建尚未就绪，稍后重试）、`Index.WikiFolderNotFound`（folders/list，`parent_id` 不存在）、`Index.WikiPageNotFound`（graph，`center_slug` 不存在）。通用鉴权与服务开通错误码见 Knowledge API 错误码文档。

> **注意**：cancel 与 progress 的错误码表未列出 `Index.IndexFrozen`，而 folders/list、index、graph、stats 均列出。对冻结知识库调用这两个接口的行为文档未明确，建议客户端统一处理该错误码。

## 来源文档

- [Wiki 生成与总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-generation)
- [取消生成](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-cancel)
- [查询生成进度](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-progress)
- [查询目录列表](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-list-folders.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-list-folders)
- [查询 Wiki 总览](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-index.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-index)
- [查询统计信息](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-stats.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-stats)
- [查询链接图谱](../../raw/application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-wiki-graph)


