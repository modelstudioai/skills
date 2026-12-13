# managed agents api dynamic workflow api

Dynamic Workflow（动态工作流）是百炼 Managed Agents API 中的一类资源，用一段完整的 JavaScript 脚本描述可复用的计算逻辑，并以「发布版本」的形式固化。本组接口只负责工作流**定义与版本**的管理（创建、查询、更新、归档、版本列举），不涉及执行与 Run 结果查询。资源 ID 形如 `wf_<ULID>`，`type` 固定为 `dynamic_workflow`。

## 接口总览

所有接口均需先完成 Endpoint 与鉴权配置（`$AGENTSTUDIO_URL` + `Authorization: Bearer $DASHSCOPE_API_KEY`），详见 API 总览与认证。完整接口清单见 [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md)。

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /dynamic_workflows` | 创建并直接发布 `version=1` |
| 列出 | `GET /dynamic_workflows` | 分页，默认不含已归档 |
| 获取最新 | `GET /dynamic_workflows/{workflow_id}` | 返回最新发布版本 |
| 更新 | `POST /dynamic_workflows/{workflow_id}` | 部分更新，有变更则升版 |
| 归档 | `POST /dynamic_workflows/{workflow_id}/archive` | 置 `archived=true`，不升版 |
| 列出版本 | `GET /dynamic_workflows/{workflow_id}/versions` | 按版本号倒序 |
| 获取固定版本 | `GET /dynamic_workflows/{workflow_id}/versions/{version}` | 返回该版本固化的脚本与 Schema |

> **注意**：更新接口使用 `POST /dynamic_workflows/{workflow_id}`（而非 `PATCH`/`PUT`），但语义是**部分更新**：省略字段保持原值。不要按 REST 惯例误用其他方法。

## 脚本与输入 Schema

### script（必填）

- 必须是完整的 JavaScript 文本。
- 第一条语句必须是**静态**的 `export const meta`（如 `export const meta = { name: 'sum-workflow' }`）。
- 正文从 `args` 读取输入，并 `return` 一个 JSON 对象。

```javascript
export const meta = { name: 'sum-workflow' }

return { sum: Number(args.a) + Number(args.b) }
```

### input_schema（可选）

- 描述 `args` 对象的 JSON Schema；声明根 `type` 时必须为 `object`。
- **服务端不做参数类型转换，也不会自动填充 `default`**，类型转换需在脚本内自行处理（如示例中的 `Number(...)`）。
- 创建时：不传、`null`、`{}` 三种写法等价，均保存为 `{}`。
- 更新时：省略表示保持原值；`null` 或 `{}` 表示清空为 `{}`。

> **注意**：`input_schema` 在创建与更新中的「省略」语义不同——创建时省略等于 `{}`，更新时省略等于保留原值。参见 [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md) 与 [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md)。

## 关键参数

### 创建请求体

| 字段 | 类型 | 必填 | 约束 |
| --- | --- | --- | --- |
| `name` | string | 是 | 非空，≤128 字符 |
| `description` | string | 否 | 用途说明 |
| `script` | string | 是 | 完整 JavaScript，见上文 |
| `input_schema` | object / null | 否 | 根 `type` 必须为 `object` |

请求体**不传资源 ID**，`id` 由服务端生成。

### 更新请求体

| 字段 | 类型 | 约束 |
| --- | --- | --- |
| `name` | string | 提供时非空且 ≤128 字符，**不允许清空** |
| `description` | string / null | 可清空 |
| `script` | string | 提供时须为有效脚本，**不允许清空** |
| `input_schema` | object / null | 省略保留；`null`/`{}` 清空为 `{}` |

请求体为 `{}` 时直接返回当前资源，**不升版**；并发编辑冲突返回 `409`。

### 分页 Query 参数

| 参数 | 适用接口 | 说明 |
| --- | --- | --- |
| `limit` | 列出工作流 / 列出版本 | 1～100，默认 20 |
| `page` | 列出工作流 / 列出版本 | 首次不传，后续传上次响应的 `next_page` |
| `include_archived` | 列出工作流 | 默认 `false` |

> **注意**：两个列表接口的游标语义不同。工作流列表按 **工作流 ID 倒序**；版本列表按 **版本号倒序**，其 `next_page` 是「上一页最后一个公开版本号」的字符串（如 `"2"`）。不要把两者的游标混用或当作不透明 token 解析。

## 使用方式

### 创建并发布版本 1

```bash
curl -X POST "$AGENTSTUDIO_URL/dynamic_workflows" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @- <<'EOF'
{
  "name": "sum-workflow",
  "description": "两个整数求和",
  "script": "export const meta = { name: 'sum-workflow' }\n\nreturn { sum: Number(args.a) + Number(args.b) }"
}
EOF
```

返回 `200` 与完整资源，`status=published`、`version=1`。**创建即发布**，无需额外发布调用。

### 更新（升版）

```bash
curl -X POST "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"description":"更新后的说明"}'
```

只要有字段实际更新，就生成并发布递增版本；响应中的 `version` 是**本次写入的固定版本**。

### 查询与版本回溯

```bash
# 列表（含归档）
curl "$AGENTSTUDIO_URL/dynamic_workflows?limit=20&include_archived=true" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 最新发布版本
curl "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 版本列表
curl "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE/versions?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 固定版本（version ≥ 1）
curl "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE/versions/1" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

需要脚本正文时，必须调用「获取最新」或「获取固定版本」；列表接口不返回脚本，详见 [列出 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list.md) 与 [获取 Dynamic Workflow 固定版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get-version.md)。

### 归档

```bash
curl -X POST "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

归档语义见 [归档 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-archive.md)：不新增版本、不改 `status`/`version`，仅把 `archived` 置为 `true`。

## 响应结构

单资源响应（创建 / 获取 / 更新 / 归档 / 固定版本）字段一致：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | `wf_<ULID>` |
| `type` | string | 固定 `dynamic_workflow` |
| `name` / `description` | string | 名称与描述 |
| `status` | string | 固定 `published` |
| `archived` | bool | 是否已归档 |
| `version` | int | 发布版本号（语义随接口不同，见下） |
| `script` / `input_schema` | string / object | 完整脚本与输入 Schema |
| `created_at` / `updated_at` | string | ISO 8601 |
| `request_id` | string | 本次请求唯一标识 |

列表响应为 `data`（摘要数组）+ `next_page`（string / null，`null` 表示末页）+ `request_id`；摘要项中 `script` 与 `input_schema` **固定为 `null`**。

`version` 的语义差异：
- 创建：固定为 `1`；
- 获取最新：当前最新发布版本号；
- 更新：本次写入的版本号（`{}` 请求时为当前版本）；
- 归档：归档前的版本号（不变）；
- 固定版本：与路径参数一致。

## 限制与注意事项

- **长度与取值**：`name` ≤128 字符且不可清空；`script` 不可清空；`limit` 1～100（默认 20）；路径 `version` 必须 ≥1。
- **并发控制**：更新遇到并发编辑冲突返回 `409`，客户端应重新获取最新版本后重试。
- **归档后只读**：仍可查询（含固定版本），但不能编辑或发起新的执行；历史 Run 与执行结果保留。列表默认过滤归档记录，需显式 `include_archived=true`。
- **无类型 coercion**：`input_schema` 仅作为约束描述，服务端不转换类型、不填 `default`，脚本需自行做健壮性处理。
- **版本不可变**：固定版本接口返回的是该版本固化的 `script` 与 `input_schema`；生产链路建议锁定版本号，避免 latest 随更新漂移。

> **注意**：`status` 在所有接口中恒为 `published`，不能用它判断资源是否可用；判断可用性请看 `archived`。另外，原文响应示例中的时间戳为 2026 年（如 `2026-11-19T01:00:00Z`），仅为示例值，不代表真实数据。

> **注意**：本组文档仅覆盖工作流定义与版本管理，未描述执行（Run）触发方式、`args` 的运行时校验行为以及脚本沙箱能力/超时限制。相关能力需查阅 Managed Agents API 其他章节，不要据此推断执行语义。

## 来源文档

- [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-api)
- [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-create)
- [获取 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get)
- [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-update)
- [列出 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list)
- [归档 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-archive)
- [列出 Dynamic Workflow 版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list-versions)
- [获取 Dynamic Workflow 固定版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get-version.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get-version)


