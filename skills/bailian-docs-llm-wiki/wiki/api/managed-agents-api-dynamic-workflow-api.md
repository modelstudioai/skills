# managed agents api dynamic workflow api

Dynamic Workflow API 是百炼 Managed Agents 体系下用于管理动态工作流定义的 RESTful 接口集合，支持通过 JavaScript 脚本定义工作流逻辑，并提供完整的版本管理能力。开发者可以通过该 API 完成工作流的创建、查询、更新、归档以及历史版本回溯等操作。

## 功能概览

Dynamic Workflow API 提供以下七个端点，覆盖工作流的全生命周期管理：

| 操作 | 方法 | 路径 |
|------|------|------|
| 创建工作流 | POST | `/dynamic_workflows` |
| 列出工作流 | GET | `/dynamic_workflows` |
| 获取最新版本 | GET | `/dynamic_workflows/{workflow_id}` |
| 更新工作流 | POST | `/dynamic_workflows/{workflow_id}` |
| 归档工作流 | POST | `/dynamic_workflows/{workflow_id}/archive` |
| 列出版本 | GET | `/dynamic_workflows/{workflow_id}/versions` |
| 获取固定版本 | GET | `/dynamic_workflows/{workflow_id}/versions/{version}` |

完整端点索引见 [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md)。

## 前提条件

所有接口均需完成 Endpoint 与鉴权配置（Bearer Token），使用 `DASHSCOPE_API_KEY` 进行认证。请求基地址为 `$AGENTSTUDIO_URL`。

## 核心概念

### 工作流脚本

每个 Dynamic Workflow 的核心是一段完整的 JavaScript 脚本。脚本要求：

- **第一条语句**必须是静态的 `export const meta`，声明工作流元信息。
- 正文从 `args` 对象读取输入参数，最终 `return` 一个 JSON 对象作为输出。

示例脚本：

```javascript
export const meta = { name: 'sum-workflow' }

return { sum: Number(args.a) + Number(args.b) }
```

### 版本机制

- **创建即发布**：调用创建接口后自动生成 `version=1`，状态为 `published`。
- **更新即升版**：每次有效字段更新都会递增版本号并发布新版本。请求体为 `{}` 时不升版，直接返回当前资源。
- **固定版本不可变**：已发布的版本脚本和 Schema 被冻结，可通过版本查询接口精确获取。

详见 [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md) 和 [获取 Dynamic Workflow 固定版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get-version.md)。

### 归档语义

归档操作不会修改 `status`（始终为 `published`）或 `version`，仅将 `archived` 标记为 `true`。归档后：

- ✅ 支持只读查询（获取详情、列出版本等）
- ❌ 不能编辑或发起新的执行
- ✅ 历史 Run 和执行结果保留

详见 [归档 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-archive.md)。

## 关键参数说明

### 创建请求体

| 参数 | 类型 | 必选 | 说明 |
|------|------|------|------|
| `name` | string | 是 | 工作流名称，非空，最多 128 字符 |
| `description` | string | 否 | 用途说明 |
| `script` | string | 是 | 完整 JavaScript 脚本 |
| `input_schema` | object / null | 否 | 输入约束 JSON Schema，根 `type` 必须为 `object` |

### 更新请求体

所有字段均为可选，省略的字段保持原值：

| 参数 | 类型 | 说明 |
|------|------|------|
| `name` | string | 不允许清空，须非空且 ≤128 字符 |
| `description` | string / null | 可传 `null` 清空 |
| `script` | string | 不允许清空，须为有效脚本 |
| `input_schema` | object / null | `null` 或 `{}` 清空为 `{}`；省略保持原值 |

> **注意**：`input_schema` 在创建和更新时的行为一致——服务端不转换参数类型，也不自动填充 `default` 值。传入 `null`、`{}` 或不传均保存为 `{}`。

### 分页参数（列表接口通用）

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `limit` | int | 20 | 单页条数，范围 1～100 |
| `page` | string | — | 分页游标，首次不传，后续传 `next_page` |
| `include_archived` | bool | false | 仅列出工作流接口支持，是否包含已归档记录 |

### 响应公共字段

所有单资源响应均包含以下字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string | 格式 `wf_<ULID>` |
| `type` | string | 固定 `dynamic_workflow` |
| `status` | string | 固定 `published` |
| `archived` | bool | 是否已归档 |
| `version` | int | 发布版本号 |
| `created_at` / `updated_at` | string | ISO 8601 时间戳 |
| `request_id` | string | 请求唯一标识 |

> **注意**：列表接口（列出工作流、列出版本）返回的摘要中 `script` 和 `input_schema` 固定为 `null`，需通过获取详情或获取固定版本接口拿到完整内容。

## 使用示例

### 创建工作流

```bash
curl -X POST "$AGENTSTUDIO_URL/dynamic_workflows" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "sum-workflow",
    "description": "两个整数求和",
    "script": "export const meta = { name: '\''sum-workflow'\'' }\n\nreturn { sum: Number(args.a) + Number(args.b) }"
  }'
```

### 更新描述（不修改脚本）

```bash
curl -X POST "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"description":"更新后的说明"}'
```

此操作会生成新版本（如 version 从 2 升至 3）。

### 获取指定历史版本

```bash
curl "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE/versions/1" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 分页列出所有工作流（含已归档）

```bash
curl "$AGENTSTUDIO_URL/dynamic_workflows?limit=20&include_archived=true" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

翻页时将响应中的 `next_page` 值作为下次请求的 `page` 参数，`next_page` 为 `null` 表示已到末页。

## 限制与注意事项

1. **并发冲突**：更新接口在并发编辑场景下可能返回 `409` 状态码，调用方应实现重试逻辑。
2. **名称不可清空**：`name` 和 `script` 在更新时不允许设为空值或 `null`，只有 `description` 和 `input_schema` 支持清空。
3. **空更新不升版**：更新请求体为 `{}` 时直接返回当前资源，不会产生新版本号。
4. **归档不可逆编辑**：归档后的工作流无法再更新或执行，但仍可查询所有历史版本。
5. **版本列表排序**：版本列表按版本号倒序返回，`next_page` 游标值为上一页最后一个版本号的字符串形式。
6. **工作流列表排序**：工作流列表按工作流 ID 倒序排列。

## 来源文档

- [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-api)
- [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-create)
- [获取 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get)
- [列出 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list)
- [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-update)
- [列出 Dynamic Workflow 版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list-versions)
- [归档 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-archive)
- [获取 Dynamic Workflow 固定版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get-version.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get-version)


