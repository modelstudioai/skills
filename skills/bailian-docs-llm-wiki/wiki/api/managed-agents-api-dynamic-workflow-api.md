# managed agents api dynamic workflow api

Dynamic Workflow API 允许开发者通过 JavaScript 脚本定义动态执行逻辑，支持工作流的创建、版本管理、查询及归档。该接口采用发布即生效的模式，每次更新都会生成新的固定版本号，确保执行环境的一致性与可追溯性。

## 核心功能与资源模型

Dynamic Workflow 是 Managed Agents API 中的核心资源之一，其生命周期由 `status`（固定为 `published`）和 `archived`（布尔值）共同标识。工作流 ID 格式统一为 `wf_<ULID>`。

主要操作包括：
*   **创建**：初始化工作流并发布版本 1。
*   **更新**：部分字段修改后自动递增版本号并发布。
*   **查询**：获取最新发布版本或指定历史版本的完整定义。
*   **列表**：分页查询工作空间下的所有工作流或特定工作流的版本历史。
*   **归档**：标记工作流为只读状态，保留历史数据但禁止新执行。

详细接口定义请参考 [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md)。

## 关键参数说明

### 请求体结构 (Create/Update)

在创建或更新工作流时，请求体包含以下关键字段：

| 参数 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `name` | string | 是 (Create)<br>否 (Update) | 工作流名称，非空，最大 128 字符。更新时不允许清空。 |
| `description` | string | 否 | 工作流用途说明。更新时可设为 `null` 以清空。 |
| `script` | string | 是 (Create)<br>否 (Update) | 完整的 JavaScript 代码。**第一条语句必须为静态的 `export const meta`**。正文从 `args` 读取输入并返回 JSON 对象。更新时不允许清空。 |
| `input_schema` | object/null | 否 | 输入约束 Schema。若不传、传 `null` 或 `{}`，均保存为 `{}`。若声明根 `type`，必须为 `object`。服务端不自动转换参数类型或填充默认值。 |

> **注意**：在 [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md) 中明确指出，`script` 字段必须是有效的 JavaScript，且首行需包含 `export const meta = { ... }` 声明，否则可能导致解析失败。

### 响应字段

所有写操作（创建、更新、归档）及读操作（获取详情）均返回完整的资源对象，包含：
*   `id`: 工作流唯一标识。
*   `version`: 当前发布的版本号（整数）。
*   `status`: 固定为 `published`。
*   `archived`: 是否已归档。
*   `created_at` / `updated_at`: ISO 8601 格式的时间戳。

## 使用方式

### 1. 创建工作流

发送 `POST /dynamic_workflows` 请求。成功创建后，服务端自动生成 ID 并发布版本 1。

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

### 2. 更新工作流

发送 `POST /dynamic_workflows/{workflow_id}` 请求。此操作为**部分更新**，省略的字段保持原值。若请求体为空对象 `{}`，则不产生新版本，直接返回当前资源。若有字段变更，版本号自动递增。

并发编辑冲突将返回 HTTP `409` 错误。详见 [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md)。

### 3. 查询版本历史

*   **列出所有版本**：`GET /dynamic_workflows/{workflow_id}/versions`，按版本号倒序返回摘要信息（不含 script 内容）。
*   **获取特定版本**：`GET /dynamic_workflows/{workflow_id}/versions/{version}`，返回该版本固定的完整脚本和 Schema。这对于复现历史执行结果至关重要。

### 4. 归档工作流

发送 `POST /dynamic_workflows/{workflow_id}/archive`。归档操作不会改变 `status` 或 `version`，仅将 `archived` 置为 `true`。归档后，工作流变为只读，无法进行编辑或发起新的执行，但历史 Run 记录保留。

## 限制与注意事项

1.  **脚本规范**：JavaScript 脚本必须以 `export const meta` 开头，这是服务端识别元数据的必要格式。
2.  **Schema 处理**：`input_schema` 遵循 JSON Schema 标准，但服务端行为较为保守，不进行隐式类型转换或默认值填充，开发者需在脚本内部自行处理参数校验。
3.  **不可逆操作**：虽然支持归档，但文档未提及“取消归档”接口。一旦归档，通常意味着该工作流进入维护或废弃阶段。
4.  **分页机制**：列表接口使用游标分页（`next_page`），而非传统的页码偏移。首次请求不传 `page`，后续请求传入上一次响应的 `next_page` 值。
5.  **数据一致性**：在 [列出 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list.md) 中，列表接口返回的 `script` 和 `input_schema` 字段固定为 `null`，以减少传输负载。如需查看具体内容，必须调用单个资源的获取接口。

## 来源文档

- [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-api)
- [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-create)
- [列出 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list)
- [获取 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get)
- [列出 Dynamic Workflow 版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list-versions)
- [归档 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-archive)
- [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-update)
- [获取 Dynamic Workflow 固定版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get-version.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get-version)


