# managed agents api dynamic workflow api

Dynamic Workflow API 允许开发者通过 RESTful 接口管理基于 JavaScript 的动态工作流，支持创建、更新、版本控制及归档操作。该 API 适用于需要灵活编排逻辑并即时发布新版本的场景，所有工作流默认处于 `published` 状态，并通过版本号追踪变更历史。

## 核心功能与资源模型

动态工作流（Dynamic Workflow）是 Managed Agents 平台中的核心资源之一，其唯一标识格式为 `wf_<ULID>`。每个工作流包含名称、描述、JavaScript 脚本以及可选的输入 Schema。

*   **脚本规范**：脚本必须遵循特定结构，第一条语句需为静态的 `export const meta`，正文部分从 `args` 对象读取输入参数，并最终 `return` 一个 JSON 对象作为执行结果。
*   **版本机制**：每次成功创建或更新工作流都会生成一个新的递增版本号。创建时初始版本为 1，更新时若字段发生变化则自动升版。
*   **状态管理**：工作流的 `status` 固定为 `published`。通过 `archived` 布尔字段区分是否已归档，归档后的工作流仅支持只读查询，不可编辑或发起新的执行。

关于工作流的基本 CRUD 操作入口，可参考 [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md) 文档索引。

## 关键参数说明

在调用 API 时，请求体中的关键字段定义如下：

| 参数名 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `name` | string | 是 (创建) / 否 (更新) | 工作流名称，非空且不超过 128 个字符。更新时不允许清空。 |
| `script` | string | 是 (创建) / 否 (更新) | 完整的 JavaScript 代码字符串。更新时若提供，必须为有效脚本且不允许清空。 |
| `input_schema` | object/null | 否 | 定义 `args` 输入的 JSON Schema。若不传、传 `null` 或 `{}`，均保存为空对象 `{}`。服务端不自动转换参数类型或填充默认值。 |
| `description` | string | 否 | 工作流用途说明，更新时可清空。 |

> **注意**：在更新工作流时，如果请求体为 `{}`（即未提供任何字段），API 将直接返回当前资源且不增加版本号。只有当至少有一个字段发生实际变更时，才会触发版本递增。详见 [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md)。

## 使用方式

### 1. 创建工作流

使用 `POST /dynamic_workflows` 接口创建新工作流。创建成功后立即发布版本 1。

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

### 2. 查询与列表

*   **获取最新发布版本**：`GET /dynamic_workflows/{workflow_id}` 返回当前最新的完整配置。
*   **列出工作流**：`GET /dynamic_workflows` 支持分页查询，默认仅返回未归档记录。可通过 `include_archived=true` 包含已归档项。响应中的 `script` 和 `input_schema` 字段在列表接口中固定为 `null`，以优化性能。
*   **版本历史**：使用 `GET /dynamic_workflows/{workflow_id}/versions` 可分页查看指定工作流的所有已发布版本摘要，按版本号倒序排列。

### 3. 更新与归档

*   **更新**：`POST /dynamic_workflows/{workflow_id}` 支持部分更新。省略的字段保持原值。并发编辑冲突时返回 HTTP 409 错误。
*   **归档**：`POST /dynamic_workflows/{workflow_id}/archive` 将工作流标记为归档状态。此操作不改变 `status` 或 `version`，但会阻止后续的编辑和新执行请求。历史运行记录保留。

具体接口的详细参数约束和响应示例，请参考 [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md) 和 [列出 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list.md)。

## 限制与注意事项

1.  **鉴权前提**：所有接口调用前需完成 Endpoint 配置及 Bearer Token 鉴权，确保 `$DASHSCOPE_API_KEY` 有效。
2.  **Schema 行为**：`input_schema` 仅用于描述输入结构，服务端不会根据 Schema 自动进行类型转换或注入默认值。开发者需在脚本内部自行处理数据校验和类型转换。
3.  **归档语义**：归档操作是不可逆的逻辑删除（除非有未公开的恢复接口，目前文档仅提及只读）。归档后无法通过常规更新接口修改脚本或元数据。
4.  **分页游标**：列表接口使用游标分页（Cursor-based Pagination）。首次请求不传 `page` 参数，后续请求需传入上一次响应中的 `next_page` 值。当 `next_page` 为 `null` 时表示已到末页。

## 来源文档

- [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-api)
- [列出 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list)
- [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-create)
- [获取 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get)
- [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-update)
- [获取 Dynamic Workflow 固定版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get-version.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get-version)
- [归档 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-archive)
- [列出 Dynamic Workflow 版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list-versions)


