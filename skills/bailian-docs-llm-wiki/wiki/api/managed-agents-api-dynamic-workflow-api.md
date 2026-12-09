# managed agents api dynamic workflow api

Dynamic Workflow API 是百炼 Managed Agents 下用于管理动态工作流定义的 REST 接口集合。动态工作流以 JavaScript 脚本为核心，通过 `args` 读取输入并返回 JSON 对象，支持版本化发布、归档和固定版本查询。本文汇总了全部 7 个端点的参数、语义和使用方式。

## 前提条件

所有接口共享同一套 Endpoint 与鉴权配置（Bearer Token），详见 [API 总览与认证](../../raw/application-api-reference/managed-agents-api/managed-agents-api-overview.md)。请求基地址为 `$AGENTSTUDIO_URL`，认证头为 `Authorization: Bearer $DASHSCOPE_API_KEY`。

## 接口总览

| 操作 | 方法 | 路径 |
|------|------|------|
| 创建 | POST | `/dynamic_workflows` |
| 列出 | GET | `/dynamic_workflows` |
| 获取最新 | GET | `/dynamic_workflows/{workflow_id}` |
| 更新 | POST | `/dynamic_workflows/{workflow_id}` |
| 归档 | POST | `/dynamic_workflows/{workflow_id}/archive` |
| 列出版本 | GET | `/dynamic_workflows/{workflow_id}/versions` |
| 获取固定版本 | GET | `/dynamic_workflows/{workflow_id}/versions/{version}` |

完整目录见 [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md)。

## 核心概念

### 资源标识

- **ID 格式**：`wf_<ULID>`，由服务端在创建时生成，客户端不传。
- **type**：固定为 `dynamic_workflow`。
- **status**：始终为 `published`；归档状态由独立的 `archived` 布尔字段表示。

### 版本机制

- 创建即发布 version 1。
- 每次有效更新自动递增版本号并发布。
- 请求体为 `{}` 时不升版，直接返回当前资源。
- 历史版本不可变，可通过固定版本接口精确获取。

### 脚本规范

脚本为完整 JavaScript，结构要求：

```javascript
export const meta = { name: 'sum-workflow' }

return { sum: Number(args.a) + Number(args.b) }
```

- 第一条语句必须是静态的 `export const meta`。
- 正文从 `args` 对象读取输入参数。
- 必须 `return` 一个 JSON 对象作为输出。

### input_schema

- 可选的 JSON Schema，描述 `args` 的结构约束。
- 根 `type` 声明时必须为 `object`。
- 不传、`null` 或 `{}` 均存储为 `{}`。
- **服务端不做类型转换，也不自动填充 `default` 值**——调用方需自行保证入参符合 schema。

## 各接口详细说明

### 创建 Dynamic Workflow

**POST** `/dynamic_workflows`

| 参数 | 类型 | 必选 | 说明 |
|------|------|------|------|
| name | string | ✅ | 非空，≤128 字符 |
| description | string | ❌ | 用途说明 |
| script | string | ✅ | 完整 JavaScript |
| input_schema | object/null | ❌ | 输入约束 |

成功返回 `200`，包含完整资源和 `version=1`。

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

详见 [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md)。

### 列出 Dynamic Workflow

**GET** `/dynamic_workflows`

| Query 参数 | 类型 | 默认值 | 说明 |
|------------|------|--------|------|
| limit | int | 20 | 单页条数，1～100 |
| page | string | — | 分页游标，首次不传 |
| include_archived | bool | false | 是否包含已归档记录 |

响应中 `data` 数组按 ID 倒序排列。**列表接口中 `script` 和 `input_schema` 固定为 `null`**，需要完整内容请调用获取接口。`next_page` 为 `null` 时表示末页。

### 获取 Dynamic Workflow

**GET** `/dynamic_workflows/{workflow_id}`

返回最新发布版本的完整资源（含 script 和 input_schema）。已归档资源仍可只读查询。

### 更新 Dynamic Workflow

**POST** `/dynamic_workflows/{workflow_id}`

部分更新语义——省略的字段保持原值：

| 参数 | 类型 | 说明 |
|------|------|------|
| name | string | 提供时须非空 ≤128 字符，不允许清空 |
| description | string/null | 可传 `null` 清空 |
| script | string | 提供时须为有效脚本，不允许清空 |
| input_schema | object/null | `null` 或 `{}` 清空为 `{}`；省略保持原值 |

有字段变更时自动发布递增版本；并发编辑冲突返回 **409**。

详见 [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md)。

### 归档 Dynamic Workflow

**POST** `/dynamic_workflows/{workflow_id}/archive`

归档语义：
- **不新增版本**，不修改 `status` 或 `version`。
- `archived` 置为 `true`。
- 归档后只读，不能编辑或发起新执行。
- 历史 Run 和执行结果保留。

详见 [归档 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-archive.md)。

### 列出 Dynamic Workflow 版本

**GET** `/dynamic_workflows/{workflow_id}/versions`

分页参数同列表接口（limit / page）。按版本号倒序返回摘要，`script` 和 `input_schema` 为 `null`。`next_page` 值为上一页最后一个版本号的字符串。

### 获取 Dynamic Workflow 固定版本

**GET** `/dynamic_workflows/{workflow_id}/versions/{version}`

路径参数 `version` 为 ≥1 的整数。返回该版本固定的完整脚本和 input_schema，不受后续更新影响。

## 通用响应字段

所有单资源接口返回以下字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| id | string | `wf_<ULID>` |
| type | string | `dynamic_workflow` |
| name | string | 工作流名称 |
| description | string | 描述 |
| status | string | 固定 `published` |
| archived | bool | 是否已归档 |
| version | int | 发布版本号 |
| script | string | 完整 JavaScript（列表接口为 null） |
| input_schema | object | 输入 Schema（列表接口为 null） |
| created_at | string | ISO 8601 创建时间 |
| updated_at | string | ISO 8601 最近修改时间 |
| request_id | string | 请求唯一标识 |

## 限制与注意事项

> **注意**：`input_schema` 仅作为元数据存储，服务端不会根据 schema 对运行时传入的 `args` 做类型转换或 default 填充。开发者需在脚本内自行处理类型校验和默认值逻辑。

- **name 长度上限**：128 字符，创建和更新时均校验。
- **并发冲突**：更新接口在并发编辑时返回 `409`，客户端应实现重试或乐观锁策略。
- **归档不可逆**：归档后无法编辑或执行，但历史数据保留；列表接口默认过滤已归档记录，需显式传 `include_archived=true` 才可见。
- **分页游标**：列表接口的 `page` 为 opaque cursor（首次不传）；版本列表的 `next_page` 为版本号字符串，两者语义不同，不要混用。
- **空更新不升版**：更新请求体为 `{}` 时返回当前资源但不产生新版本，可用于读取最新状态而不触发副作用。

## 来源文档

- [Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-api)
- [创建 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-create.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-create)
- [列出 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list)
- [获取 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get)
- [更新 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-update.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-update)
- [归档 Dynamic Workflow](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-archive)
- [列出 Dynamic Workflow 版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-list-versions.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-list-versions)
- [获取 Dynamic Workflow 固定版本](../../raw/application-api-reference/managed-agents-api/dynamic-workflow-api/dynamic-workflow-get-version.md) · [官网](https://help.aliyun.com/zh/model-studio/dynamic-workflow-get-version)


