# managed agents api dynamic workflow api

Dynamic Workflow API 是百炼 Managed Agents 体系下用于管理动态工作流定义的 RESTful 接口集合。开发者可以通过 JavaScript 脚本定义工作流逻辑，并通过 API 完成创建、更新、查询、归档及版本管理等全生命周期操作。每次有效更新会自动发布递增版本，支持按版本号回溯历史快照。

## 接口总览

| 操作 | 方法 | 路径 |
|------|------|------|
| 创建工作流 | POST | `/dynamic_workflows` |
| 列出工作流 | GET | `/dynamic_workflows` |
| 获取工作流（最新版本） | GET | `/dynamic_workflows/{workflow_id}` |
| 更新工作流 | POST | `/dynamic_workflows/{workflow_id}` |
| 归档工作流 | POST | `/dynamic_workflows/{workflow_id}/archive` |
| 列出版本 | GET | `/dynamic_workflows/{workflow_id}/versions` |
| 获取固定版本 | GET | `/dynamic_workflows/{workflow_id}/versions/{version}` |

所有接口均需完成 Endpoint 与鉴权配置，使用 `Authorization: Bearer $DASHSCOPE_API_KEY` 进行认证。详见 [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md) 索引页中引用的 API 总览与认证文档。

## 核心概念

### 资源标识

- **工作流 ID**：格式为 `wf_<ULID>`，由服务端在创建时自动生成，请求体中不传。
- **type**：固定为 `dynamic_workflow`。
- **status**：固定为 `published`，创建即发布。
- **archived**：布尔值，表示是否已归档。归档不改变 `status` 和 `version`。

### 版本机制

- 创建时自动发布 `version=1`。
- 更新时若有字段变更，自动递增版本号并发布；请求体为 `{}` 时不升版，直接返回当前资源。
- 每个版本的 `script` 和 `input_schema` 是不可变快照，可通过固定版本接口精确获取。

## 关键参数说明

### 创建请求体

参考 [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md)：

| 参数 | 类型 | 必选 | 说明 |
|------|------|------|------|
| `name` | string | ✅ | 工作流名称，非空，最多 128 字符 |
| `description` | string | ❌ | 用途说明 |
| `script` | string | ✅ | 完整 JavaScript 脚本（见下方脚本规范） |
| `input_schema` | object / null | ❌ | 输入约束 JSON Schema，描述 `args` 对象 |

### 脚本规范

脚本必须满足以下结构：

```javascript
export const meta = { name: 'sum-workflow' }

return { sum: Number(args.a) + Number(args.b) }
```

- 第一条语句必须是静态的 `export const meta`。
- 正文通过 `args` 读取输入参数，最终 `return` 一个 JSON 对象。

### input_schema 行为

- 不传、`null` 或 `{}` 均保存为 `{}`。
- 声明根 `type` 时必须为 `object`。
- **服务端不转换参数类型，也不自动填充 `default`**。

### 更新请求体

参考 [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md)，采用部分更新语义：

| 参数 | 类型 | 说明 |
|------|------|------|
| `name` | string | 提供时须非空且 ≤128 字符，不允许清空 |
| `description` | string / null | 可清空（传 `null`） |
| `script` | string | 提供时须为有效脚本，不允许清空 |
| `input_schema` | object / null | 省略保持原值；`null` 或 `{}` 清空为 `{}` |

> **注意**：并发编辑冲突时服务端返回 HTTP `409`，客户端需实现重试或冲突处理逻辑。

### 分页参数（列表接口通用）

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `limit` | int | 20 | 单页条数，范围 1～100 |
| `page` | string | 不传 | 分页游标，传上一次响应的 `next_page` |
| `include_archived` | bool | false | 仅工作流列表接口支持，是否包含已归档记录 |

列表响应中 `script` 和 `input_schema` 固定为 `null`（摘要模式），需通过详情或固定版本接口获取完整内容。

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

### 获取固定版本

```bash
curl "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE/versions/1" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

参考 [获取 Dynamic Workflow 固定版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get-version.md)，该接口返回指定版本不可变的脚本和 Schema 快照。

### 归档工作流

```bash
curl -X POST "$AGENTSTUDIO_URL/dynamic_workflows/wf_01M7RMD9PRNVEPY2QKW1MA36TE/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

## 限制与注意事项

1. **归档后只读**：归档后的工作流仍可查询（包括版本历史），但不能编辑或发起新的执行。历史 Run 和执行结果保留。参考 [归档 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-archive.md)。

2. **列表排序差异**：工作流列表按 ID 倒序排列；版本列表按版本号倒序排列。版本列表的 `next_page` 值为上一页最后一个版本号的字符串形式。

3. **无删除接口**：当前 API 仅提供归档操作，不支持物理删除工作流。

4. **脚本校验**：创建和更新时 `script` 必须为有效 JavaScript，且首条语句为 `export const meta`；不符合要求会被拒绝。

5. **Schema 不做运行时强制**：`input_schema` 仅作为元数据存储，服务端不会据此做参数类型转换或默认值填充，调用方需自行保证输入合规。

## 来源文档

- [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-api)
- [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-create)
- [列出 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list)
- [获取 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get)
- [归档 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-archive)
- [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-update)
- [获取 Dynamic Workflow 固定版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get-version.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get-version)
- [列出 Dynamic Workflow 版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list-versions)


