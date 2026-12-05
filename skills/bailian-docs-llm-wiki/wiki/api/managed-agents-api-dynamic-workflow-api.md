# managed agents api dynamic workflow api

Dynamic Workflow API 是百炼 Managed Agents 体系下用于管理动态工作流定义的 RESTful 接口集合。开发者可通过 JavaScript 脚本定义工作流逻辑，平台自动管理版本发布与归档生命周期。本文档汇总了创建、查询、更新、归档及版本管理等全部操作的接口规范与关键约束。

## 功能概览

Dynamic Workflow API 提供以下七项操作（详见 [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md)）：

| 操作 | 方法 | 路径 |
|------|------|------|
| 创建工作流 | POST | `/dynamic_workflows` |
| 列出工作流 | GET | `/dynamic_workflows` |
| 获取工作流（最新版本） | GET | `/dynamic_workflows/{workflow_id}` |
| 更新工作流 | POST | `/dynamic_workflows/{workflow_id}` |
| 归档工作流 | POST | `/dynamic_workflows/{workflow_id}/archive` |
| 列出版本 | GET | `/dynamic_workflows/{workflow_id}/versions` |
| 获取固定版本 | GET | `/dynamic_workflows/{workflow_id}/versions/{version}` |

所有接口均需完成 Endpoint 与鉴权配置，使用 `Authorization: Bearer $DASHSCOPE_API_KEY` 进行认证。

## 核心概念

### 资源标识与类型

- **ID 格式**：`wf_<ULID>`，由服务端在创建时自动生成，请求体中不传 ID。
- **type**：固定为 `dynamic_workflow`。
- **status**：始终为 `published`；归档状态通过独立的 `archived` 布尔字段表示，而非修改 status。

### 脚本规范

工作流的核心是一段完整的 JavaScript 脚本（`script` 字段）。脚本必须满足以下结构要求：

1. **第一条语句**必须是静态的 `export const meta`，用于声明元信息。
2. **正文**从 `args` 对象读取输入参数，最终 `return` 一个 JSON 对象作为输出。

示例脚本：
```javascript
export const meta = { name: 'sum-workflow' }

return { sum: Number(args.a) + Number(args.b) }
```

### 输入 Schema（input_schema）

可选的 JSON Schema，用于描述 `args` 的结构约束：

- 不传、`null` 或 `{}` 均保存为 `{}`。
- 若声明根 `type`，必须为 `object`。
- **服务端不做参数类型转换，也不自动填充 `default` 值**——调用方需自行保证传入参数的类型正确性。

## 各接口详细说明

### 创建工作流

参考 [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md)。

**POST** `/dynamic_workflows`

| 参数 | 类型 | 必选 | 说明 |
|------|------|------|------|
| name | string | ✅ | 非空，最多 128 字符 |
| description | string | ❌ | 用途说明 |
| script | string | ✅ | 完整 JavaScript 脚本 |
| input_schema | object/null | ❌ | 输入约束 Schema |

创建成功即发布 version=1，返回完整资源对象。

### 列出工作流

**GET** `/dynamic_workflows`

| Query 参数 | 类型 | 默认值 | 说明 |
|------------|------|--------|------|
| limit | int | 20 | 单页条数，范围 1～100 |
| page | string | — | 分页游标，首次不传，后续传 `next_page` |
| include_archived | bool | false | 是否包含已归档记录 |

响应中 `data` 数组按工作流 ID 倒序排列。**列表接口中 `script` 和 `input_schema` 固定返回 `null`**，需通过获取接口拿到完整内容。`next_page` 为 `null` 时表示已到末页。

### 获取工作流（最新版本）

**GET** `/dynamic_workflows/{workflow_id}`

返回该工作流的最新发布版本，包含完整的 `script` 和 `input_schema`。已归档资源同样支持只读查询。

### 更新工作流

参考 [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md)。

**POST** `/dynamic_workflows/{workflow_id}`

采用部分更新语义：省略的字段保持原值。

| 参数 | 类型 | 说明 |
|------|------|------|
| name | string | 提供时须非空且 ≤128 字符，不允许清空 |
| description | string/null | 可传 `null` 清空 |
| script | string | 提供时须为有效脚本，不允许清空 |
| input_schema | object/null | `null` 或 `{}` 清空为 `{}`；省略保持原值 |

**版本行为**：有字段实际变更时自动递增版本号并发布；请求体为 `{}` 时直接返回当前资源，不升版。并发编辑冲突返回 HTTP `409`。

### 归档工作流

参考 [归档 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-archive.md)。

**POST** `/dynamic_workflows/{workflow_id}/archive`

归档的关键语义：
- **不新增版本**，不修改 `status` 或 `version`，仅将 `archived` 置为 `true`。
- 归档后仍可只读查询（获取详情、列出版本等），但**不能编辑或发起新的执行**。
- 历史 Run 和执行结果保留不受影响。

> **注意**：归档不等于删除。`status` 始终保持 `published`，判断工作流是否可用应检查 `archived` 字段而非 `status`。

### 列出版本

**GET** `/dynamic_workflows/{workflow_id}/versions`

分页参数与列出工作流一致（`limit`、`page`）。返回按版本号倒序的版本摘要列表，`script` 和 `input_schema` 同样固定为 `null`。`next_page` 的值为上一页最后一个版本号的字符串形式。

### 获取固定版本

**GET** `/dynamic_workflows/{workflow_id}/versions/{version}`

路径参数 `version` 为 ≥1 的整数。返回该版本固定的完整脚本与输入 Schema，适用于需要锁定特定版本执行的场景。

## 通用响应字段

所有单资源接口返回以下字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| id | string | `wf_<ULID>` |
| type | string | 固定 `dynamic_workflow` |
| name / description | string | 名称与描述 |
| status | string | 固定 `published` |
| archived | bool | 是否已归档 |
| version | int | 发布版本号 |
| script | string | 完整脚本（列表接口中为 null） |
| input_schema | object | 输入 Schema（列表接口中为 null） |
| created_at / updated_at | string | ISO 8601 时间戳 |
| request_id | string | 本次请求唯一标识 |

## 限制与注意事项

1. **name 长度上限**：128 字符，创建和更新时均校验。
2. **脚本不可清空**：更新时 `script` 和 `name` 不允许设为空值；`description` 可通过 `null` 清空。
3. **无类型转换**：`input_schema` 仅作声明式约束，服务端不会自动转换参数类型或填充默认值，调用方需在脚本中自行处理（如示例中的 `Number(args.a)`）。
4. **并发控制**：更新操作存在乐观锁机制，冲突时返回 `409`，客户端应重试。
5. **分页上限**：`limit` 最大 100，超出范围的行为未定义，建议严格控制在 1～100。
6. **归档不可逆**：当前 API 未提供取消归档接口，归档前请确认工作流不再需要编辑或执行。

## 来源文档

- [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-create)
- [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-api)
- [列出 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list)
- [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-update)
- [获取 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get)
- [归档 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-archive)
- [列出 Dynamic Workflow 版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list-versions)
- [获取 Dynamic Workflow 固定版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get-version.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get-version)


