# managed agents api dynamic workflow api

Dynamic Workflow 是百炼 Managed Agents 中以 JavaScript 脚本定义的动态工作流资源，通过 `/dynamic_workflows` 系列接口进行管理。每次创建或有效更新都会自动发布一个递增的固定版本（`version`），历史版本的脚本与输入 Schema 不可变，可单独查询。本文汇总资源模型、接口清单、关键参数与使用约束，接口目录见 [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md)。

## 前提

所有接口共用同一套 Endpoint 与鉴权配置（`$AGENTSTUDIO_URL` + `Authorization: Bearer $DASHSCOPE_API_KEY`），详见 Managed Agents API 总览与认证文档。请求体为 JSON，需带 `Content-Type: application/json`。

## 接口一览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /dynamic_workflows` | 创建并发布 `version=1` |
| 列出 | `GET /dynamic_workflows` | 分页列出工作空间内工作流，默认排除已归档 |
| 获取最新 | `GET /dynamic_workflows/{workflow_id}` | 返回最新发布版本 |
| 更新 | `POST /dynamic_workflows/{workflow_id}` | 部分更新，发布下一版本 |
| 归档 | `POST /dynamic_workflows/{workflow_id}/archive` | 置 `archived=true`，不升版 |
| 列出版本 | `GET /dynamic_workflows/{workflow_id}/versions` | 按版本号倒序分页 |
| 获取固定版本 | `GET /dynamic_workflows/{workflow_id}/versions/{version}` | 返回该版本冻结的脚本与 Schema |

注意：更新使用 `POST` 而非 `PUT/PATCH`；归档也是 `POST` 子资源动作，无请求体。

## 资源模型与关键参数

### 公共响应字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | 工作流 ID，格式 `wf_<ULID>`，服务端生成，请求体不传 |
| `type` | string | 固定 `dynamic_workflow` |
| `name` / `description` | string | 名称与用途说明 |
| `status` | string | 固定 `published`（创建即发布，无草稿态） |
| `archived` | bool | 是否已归档 |
| `version` | int | 发布版本号，从 1 起递增 |
| `script` / `input_schema` | string / object | 完整脚本与输入 Schema；**列表类接口中固定为 `null`** |
| `created_at` / `updated_at` | string | ISO 8601 时间 |
| `request_id` | string | 本次请求唯一标识，排查问题时提供 |

### 写入参数

- `name`：创建必填、更新可选；非空，最多 128 字符，更新时不允许清空。
- `description`：可选，更新时可传 `null` 清空。
- `script`：创建必填、更新可选；必须是完整有效的 JavaScript，不允许清空。
- `input_schema`：可选 JSON Schema，描述工作流入参 `args`。
  - 创建时不传、`null` 或 `{}` 一律保存为 `{}`（见 [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md)）。
  - 更新时省略保持原值，`null` 或 `{}` 清空为 `{}`。
  - 声明根 `type` 时必须为 `object`。
  - **服务端不做参数类型转换，也不自动填充 `default`**，类型转换需在脚本内自行处理（如 `Number(args.a)`）。

### 脚本约定

第一条语句必须是静态的 `export const meta`，随后从 `args` 读取输入并 `return` 一个 JSON 对象：

```javascript
export const meta = { name: 'sum-workflow' }

return { sum: Number(args.a) + Number(args.b) }
```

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

返回 `200` 与完整资源，`version=1`、`status=published`。

### 部分更新与版本递增

省略字段保持原值；有字段实际写入时生成并发布递增版本；请求体为 `{}` 时直接返回当前资源且**不升版**。并发编辑冲突返回 `409`，需重新获取最新版本后重试。详见 [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md)。

```bash
curl -X POST "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"description":"更新后的说明"}'
```

### 分页查询

列表与版本列表共用游标式分页：

- `limit`：1～100，默认 20。
- `page`：首次不传，后续传上一次响应的 `next_page`；`next_page` 为 `null` 表示末页。
- `include_archived`（仅工作流列表）：默认 `false`，需要归档记录时显式传 `true`。

工作流列表按工作流 ID 倒序；版本列表按版本号倒序，其 `next_page` 为上一页最后一个版本号的字符串（如 `"2"`）。由于列表项的 `script` 与 `input_schema` 恒为 `null`，需要脚本内容时必须再调用获取接口。

### 版本固定读取

```bash
curl "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE/versions/1" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

`version` 为 int 且 ≥ 1，返回该版本冻结的 `script` 与 `input_schema`，适合在生产执行链路中锁定确定版本，避免最新版本的变更影响线上行为（见 [获取 Dynamic Workflow 固定版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get-version.md)）。

### 归档

```bash
curl -X POST "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

归档不新增版本、不修改 `status` 与 `version`，仅将 `archived` 置为 `true`。归档后仍可只读查询，但不能编辑或发起新的执行；历史 Run 与执行结果保留（见 [归档 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-archive.md)）。

## 限制和注意事项

- 名称长度上限 128 字符；`name` 与 `script` 不可清空。
- `input_schema` 根类型只能是 `object`；无类型转换、无 `default` 填充。
- 无草稿/发布分离流程：写入即发布，回滚需通过读取旧版本脚本再更新的方式实现。
- 更新为整体覆盖式字段写入（尤其 `script` 必须提交完整脚本），不支持局部片段补丁。
- 归档为不可编辑状态，且当前接口集合中未提供“取消归档”操作。
- 并发写入返回 `409`，客户端应实现读取—重试逻辑。

> **注意**：`status` 在所有接口中恒为 `published`，是否可用应以 `archived` 判断，不要用 `status` 作为生命周期判据。归档接口文档明确“归档后不能编辑或发起新的执行”，但更新接口文档只描述了 `409` 冲突，未给出对已归档资源写入的错误码，实际调用需按失败处理并校验 `archived`。

> **注意**：版本列表返回项中的 `archived`、`created_at`、`updated_at` 与资源级字段同名，文档未说明它们是版本快照值还是当前资源值；示例中版本 3 的 `updated_at` 与工作流最新修改时间一致，倾向于资源级时间。若需版本级审计信息，请以固定版本接口返回为准，不要依赖列表项时间戳。

> **注意**：工作流列表与版本列表的 `next_page` 语义不同（前者为不透明游标，后者为版本号字符串），但都要求原样回传，不要自行解析或构造游标值。

## 来源文档

- [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-api)
- [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-create)
- [获取 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get)
- [列出 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list)
- [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-update)
- [归档 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-archive)
- [列出 Dynamic Workflow 版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list-versions)
- [获取 Dynamic Workflow 固定版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get-version.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get-version)


