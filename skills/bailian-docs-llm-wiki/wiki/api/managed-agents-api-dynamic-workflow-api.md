# managed agents api dynamic workflow api

Dynamic Workflow API 是百炼 Managed Agents 平台中用于管理动态工作流生命周期的 RESTful 接口集合。开发者可通过该 API 创建、查询、更新和归档基于 JavaScript 脚本的动态工作流，每次有效更新自动发布递增版本，支持按版本号回溯历史定义。所有接口共享统一的 Endpoint 与鉴权机制（Bearer Token），资源 ID 格式为 `wf_<ULID>`。

## 接口总览

| 操作 | 方法 | 路径 |
|------|------|------|
| 创建工作流 | POST | `/dynamic_workflows` |
| 列出工作流 | GET | `/dynamic_workflows` |
| 获取最新版本 | GET | `/dynamic_workflows/{workflow_id}` |
| 更新工作流 | POST | `/dynamic_workflows/{workflow_id}` |
| 归档工作流 | POST | `/dynamic_workflows/{workflow_id}/archive` |
| 列出版本 | GET | `/dynamic_workflows/{workflow_id}/versions` |
| 获取固定版本 | GET | `/dynamic_workflows/{workflow_id}/versions/{version}` |

完整接口目录参见 [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md)。

## 核心概念

### 脚本结构

每个工作流的核心是一段完整的 JavaScript 脚本。脚本第一条语句必须为静态的 `export const meta`，正文通过 `args` 对象读取输入参数，最终 `return` 一个 JSON 对象作为输出。示例：

```javascript
export const meta = { name: 'sum-workflow' }

return { sum: Number(args.a) + Number(args.b) }
```

### 版本机制

- **创建**即发布 version 1，状态固定为 `published`。
- **更新**时只要有字段变更就自动递增版本号；请求体为 `{}` 时不升版，直接返回当前资源。
- **归档**不改变 `status` 或 `version`，仅将 `archived` 置为 `true`。

### input_schema

可选的 JSON Schema，用于描述 `args` 的结构约束。声明根 `type` 时必须为 `object`。服务端**不做类型转换**，也**不自动填充 default 值**——调用方需自行保证传入参数的类型正确。

## 关键参数说明

### 创建请求体

详见 [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md)。

| 字段 | 类型 | 必选 | 说明 |
|------|------|------|------|
| `name` | string | ✅ | 非空，最多 128 字符 |
| `description` | string | ❌ | 用途说明 |
| `script` | string | ✅ | 完整 JavaScript 脚本 |
| `input_schema` | object/null | ❌ | 输入约束；不传/null/`{}` 均存为 `{}` |

### 更新请求体

所有字段均可选，省略则保持原值。`name` 和 `script` 提供时不允许清空；`description` 可设为 `null` 清空；`input_schema` 设为 `null` 或 `{}` 等效于清空。并发编辑冲突返回 HTTP `409`。

### 列表分页参数

适用于列出工作流和列出版本两个接口：

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `limit` | int | 20 | 单页条数，范围 1–100 |
| `page` | string | — | 游标，首次不传，后续传 `next_page` |
| `include_archived` | bool | false | 仅列出工作流时可用 |

> **注意**：列表接口返回的摘要中 `script` 和 `input_schema` 固定为 `null`，需要完整内容请调用获取接口。版本列表的 `next_page` 值为上一页最后一个版本号的字符串形式（如 `"2"`），与工作流列表中游标的语义不同，使用时需注意区分。

## 使用方式

### 前置条件

所有接口均需完成 Endpoint 与鉴权配置，请求头携带 `Authorization: Bearer $DASHSCOPE_API_KEY`。

### 典型流程

```bash
# 1. 创建工作流（自动发布 v1）
curl -X POST "$AGENTSTUDIO_URL/dynamic_workflows" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "sum-workflow",
    "script": "export const meta = { name: '\''sum-workflow'\'' }\n\nreturn { sum: Number(args.a) + Number(args.b) }"
  }'

# 2. 更新描述（自动发布 v2）
curl -X POST "$AGENTSTUDIO_URL/dynamic_workflows/wf_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"description": "两数求和工作流"}'

# 3. 获取固定的 v1 版本
curl "$AGENTSTUDIO_URL/dynamic_workflows/wf_xxx/versions/1" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 4. 归档（只读，不可再编辑或执行）
curl -X POST "$AGENTSTUDIO_URL/dynamic_workflows/wf_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 响应公共字段

所有单资源响应均包含以下字段：

| 字段 | 说明 |
|------|------|
| `id` | 工作流 ID，格式 `wf_<ULID>` |
| `type` | 固定 `dynamic_workflow` |
| `status` | 固定 `published` |
| `archived` | 是否已归档 |
| `version` | 发布版本号 |
| `created_at` / `updated_at` | ISO 8601 时间戳 |
| `request_id` | 本次请求唯一标识，用于排查问题 |

## 限制与注意事项

1. **归档后不可写**：归档后的工作流仅支持只读查询（[获取 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get.md) 和获取固定版本），不能编辑或发起新执行，但历史 Run 和执行结果保留。
2. **并发冲突**：更新接口在并发编辑场景下返回 `409`，客户端应实现重试或乐观锁逻辑。
3. **无删除接口**：当前 API 仅提供归档操作，不支持物理删除工作流。
4. **脚本校验**：`script` 字段在创建和更新时均需为有效 JavaScript，首行必须包含 `export const meta`。
5. **Schema 不做运行时强制**：`input_schema` 仅作为元数据存储，服务端不据此做参数类型转换或默认值填充，实际校验逻辑需在脚本内自行实现。

## 来源文档

- [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-create)
- [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-api)
- [列出 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list)
- [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-update)
- [获取 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get)
- [归档 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-archive)
- [列出 Dynamic Workflow 版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list-versions)
- [获取 Dynamic Workflow 固定版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get-version.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get-version)


