# managed agents api dynamic workflow api

Dynamic Workflow 是 Managed Agents API 中用于管理「JavaScript 脚本型工作流定义」的一组 REST 接口，覆盖创建、查询、更新、归档以及版本查询共 7 个端点。工作流定义由 `name`、`description`、`script` 和 `input_schema` 构成，每次有效写入都会发布一个递增的固定版本，便于按版本回溯脚本与输入约束。本文汇总各端点的路径、参数、返回结构与使用约束，供集成开发参考。

## 功能与适用范围

- 工作流逻辑由**完整的 JavaScript 脚本**描述，不依赖具体大模型；本组接口只负责定义与版本管理，文档中未涉及模型选择或推理参数。
- 资源类型固定为 `dynamic_workflow`，ID 格式为 `wf_<ULID>`，由服务端生成，请求体不接受资源 ID。
- 状态字段 `status` 恒为 `published`（无草稿态），是否停用由布尔字段 `archived` 表达。
- 端点清单见目录页 [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md)。

| 操作 | 方法与路径 |
| --- | --- |
| 创建 | `POST /dynamic_workflows` |
| 列出 | `GET /dynamic_workflows` |
| 获取最新版本 | `GET /dynamic_workflows/{workflow_id}` |
| 更新（部分更新） | `POST /dynamic_workflows/{workflow_id}` |
| 归档 | `POST /dynamic_workflows/{workflow_id}/archive` |
| 列出版本 | `GET /dynamic_workflows/{workflow_id}/versions` |
| 获取固定版本 | `GET /dynamic_workflows/{workflow_id}/versions/{version}` |

所有接口均需先完成 Endpoint 与鉴权配置（`$AGENTSTUDIO_URL` + `Authorization: Bearer $DASHSCOPE_API_KEY`），详见 Managed Agents API 总览与认证。

## 关键参数

### 脚本与输入 Schema

- `script`（string，创建必填）：完整 JavaScript。**第一条语句必须是静态的 `export const meta`**，正文从 `args` 读取输入，并 `return` 一个 JSON 对象。
- `input_schema`（object / null，可选）：描述 `args` 的输入约束。创建时不传、传 `null` 或 `{}` 都保存为 `{}`；若声明根 `type`，必须为 `object`。
- `name`：非空，最长 128 字符；更新时不允许清空。
- `description`：可通过更新置为 `null` 清空。

> **注意**：服务端**不做参数类型转换，也不会自动填充 Schema 中的 `default`**。`args` 中的值按调用方传入的原样交给脚本，需要数值运算时请在脚本内显式转换（如示例中的 `Number(args.a)`），默认值也需自行在脚本中兜底。参见 [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md)。

### 分页参数

| 参数 | 适用端点 | 说明 |
| --- | --- | --- |
| `limit` | 列出工作流 / 列出版本 | 1～100，默认 20 |
| `page` | 列出工作流 / 列出版本 | 游标，首次不传，后续传上次响应的 `next_page` |
| `include_archived` | 仅列出工作流 | 默认 `false`，即默认只返回未归档记录 |

排序规则：工作流列表按 **工作流 ID 倒序**；版本列表按 **版本号倒序**。

> **注意**：两类列表的 `next_page` 语义不同。版本列表的 `next_page` 是「上一页最后一个公开版本号的字符串」（如 `"2"`），而工作流列表是不透明游标。不要把版本号游标与工作流游标混用，也不要在两个端点间传递游标。详见 [列出 Dynamic Workflow 版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list-versions.md)。

### 公共响应字段

`id`、`type`、`name`、`description`、`status`、`archived`、`version`、`script`、`input_schema`、`created_at` / `updated_at`（ISO 8601）、`request_id`。

> **注意**：两个列表端点返回的是**摘要**，其中 `script` 与 `input_schema` 固定为 `null`，并非「脚本为空」。要拿到脚本正文，必须再调用获取详情或获取固定版本接口。

## 使用方式

### 1. 创建并发布版本 1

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

返回 `200` 与完整资源，`version=1`、`status=published`。**创建成功即已发布**，无需额外发布调用。

### 2. 查询

```bash
# 列表（含归档）
curl "$AGENTSTUDIO_URL/dynamic_workflows?limit=20&include_archived=true" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 最新发布版本
curl "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 固定版本（version >= 1）
curl "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE/versions/1" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

获取详情返回的是**最新发布版本**；获取固定版本返回该版本冻结的 `script` 与 `input_schema`，响应中的 `version` 与路径参数一致。已归档资源仍可只读查询。

### 3. 部分更新并升版

```bash
curl -X POST "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"description":"更新后的说明"}'
```

语义要点（见 [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md)）：

- 省略的字段保持原值；有字段实际更新时生成并发布递增版本，响应返回本次写入的固定版本资源。
- 请求体为 `{}` 时直接返回当前资源，**不升版**。
- `input_schema` 传 `null` 或 `{}` 表示清空为 `{}`，与「省略保持原值」不同。
- `name` 与 `script` 不允许清空；提供 `script` 时必须是有效脚本。
- 并发编辑冲突返回 `409`，建议客户端在更新前读取最新版本并重试。

### 4. 归档

```bash
curl -X POST "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

归档**不新增版本、不修改 `status` 与 `version`**，仅将 `archived` 置为 `true`。归档后：可只读查询；不能编辑、不能发起新的执行；历史 Run 与执行结果保留。

## 限制与注意事项

- **无草稿态**：`status` 恒为 `published`，判断资源是否可用请读 `archived`，不要依赖 `status`。
- **列表默认过滤归档**：`include_archived` 默认 `false`，做全量盘点时务必显式传 `true`。
- **版本不可变**：更新只会追加新版本，历史版本的脚本与 Schema 可通过固定版本接口精确取回，适合在生产调用中锁定版本号。
- **并发写入**：更新接口存在 `409` 冲突返回，多客户端场景需实现读-改-重试。
- **命名与长度**：`name` ≤ 128 字符且非空；`limit` 上限 100，超过需分页遍历 `next_page` 直到为 `null`。

> **注意**：本组文档仅覆盖工作流**定义与版本管理**，未包含执行（Run）创建/查询接口，也未提供取消归档（unarchive）端点；归档文档中提到的「不能发起新的执行」「历史 Run 保留」需参考执行相关文档确认具体行为。集成前请以最新的 Managed Agents API 总览为准。

## 来源文档

- [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-create)
- [列出 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list)
- [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-api)
- [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-update)
- [归档 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-archive)
- [获取 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get)
- [获取 Dynamic Workflow 固定版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get-version.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get-version)
- [列出 Dynamic Workflow 版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list-versions)


