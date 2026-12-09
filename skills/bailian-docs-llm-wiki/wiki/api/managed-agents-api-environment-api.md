# managed agents api environment api

Environment（运行环境）定义智能体工具调用的执行沙箱与预装依赖，独立于智能体管理，可被多个会话复用。本页面汇总 Environment API 的六个操作接口、核心参数结构及使用注意事项，帮助开发者快速集成环境管理能力。

## 功能概览

Environment API 提供完整的生命周期管理，包括创建、查询、列出、更新、归档和删除。所有接口均需完成 Endpoint 与鉴权配置（Bearer Token 方式），详见 [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md) 总览页。

| 操作 | HTTP 方法 | 路径 |
|------|-----------|------|
| 创建 | POST | `/environments` |
| 获取 | GET | `/environments/{environment_id}` |
| 列出 | GET | `/environments` |
| 更新 | POST | `/environments/{environment_id}` |
| 归档 | POST | `/environments/{environment_id}/archive` |
| 删除 | DELETE | `/environments/{environment_id}` |

## 核心数据结构

### Environment 对象字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | string | 环境 ID，格式 `env_<ULID>` |
| `type` | string | 固定为 `environment` |
| `name` | string | 工作空间内唯一名称 |
| `description` | string | 用途说明 |
| `scope` | string | 作用域，当前仅支持 `organization`（工作空间全部成员可见） |
| `config` | object | 运行时配置（见下方） |
| `metadata` | object | 业务自定义键值，不影响运行行为 |
| `archived_at` | string \| null | 归档时间，未归档时为 `null` |
| `created_at` | string | 创建时间，ISO 8601 |
| `updated_at` | string | 最近更新时间，ISO 8601 |

### config 子结构

```json
{
  "type": "cloud",
  "packages": {
    "apt": ["ffmpeg"],
    "pip": ["pandas", "numpy"],
    "npm": ["lodash"]
  },
  "networking": {"type": "unrestricted"}
}
```

- **`config.type`**：目前仅支持 `cloud`（云端容器），创建后不可修改。
- **`config.packages`**：按包管理器分组，支持 `apt`（Debian/Ubuntu）、`pip`（Python）、`npm`（Node.js）。安装可能需要预热时间，完成前环境不可被会话绑定。
- **`config.networking`**：网络策略，目前仅支持 `{"type": "unrestricted"}`（放行全部出站访问）。

## 关键操作详解

### 创建 Environment

通过 [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) 接口创建运行环境。`name` 为必填项，其余均可选；未传入 `config` 时服务端默认补全为 `cloud` 类型。

```bash
curl -X POST "$AGENTSTUDIO_URL/environments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data-sandbox",
    "config": {
      "type": "cloud",
      "packages": {"pip": ["pandas", "numpy"]},
      "networking": {"type": "unrestricted"}
    }
  }'
```

### 更新 Environment

[更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md) 采用**部分更新**语义：传入字段覆盖原值，未传字段保留。需特别注意：

- `config.packages` 传入即**整体替换**（含子键 `apt`、`pip`、`npm`），未列出的包将被移除。
- `metadata` 传入即整体替换，不做键级合并。
- `config.type` 不可变，传入异于原值将报错。
- 已绑定的运行中会话使用绑定时的快照，不受更新影响；新会话使用更新后的环境。

### 列出 Environment

分页返回当前工作空间下的环境，按 `created_at` 倒序排列。

| 查询参数 | 类型 | 默认值 | 说明 |
|----------|------|--------|------|
| `limit` | int | 20 | 每页数量，最大 100 |
| `page` | string | — | 游标，首次不传，后续传上次响应的 `next_page` |
| `include_archived` | bool | false | 是否包含已归档环境 |

### 归档与删除

- **归档**（软删除）：环境保留但默认不出现在列表中，仍可被 GET 查询，已绑定会话继续可用。响应中 `archived_at` 被填入归档时间。
- **删除**（硬删除）：环境配置一并清除，**不可恢复**。若需保留配置请改用归档。删除响应 `type` 为 `environment_deleted`。

## SDK 调用示例

Python / Java SDK 均封装了对应方法：

```python
# 创建
env = client.environments.create(name="my-env", config={...})
# 获取
env = client.environments.retrieve("env_xxx")
# 列出
for env in client.environments.list(limit=20):
    print(env.id, env.name)
# 更新
client.environments.update("env_xxx", description="新描述")
# 归档
client.environments.archive("env_xxx")
# 删除
client.environments.delete("env_xxx")
```

## 限制与注意事项

> **注意**：[创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) 文档中响应字段将请求标识命名为 `requestId`（驼峰），而获取、列出、更新等接口使用 `request_id`（下划线）。实际开发中请以接口返回的 JSON 为准，两种命名可能因版本迭代存在差异。

- **环境 ID 格式不一致**：创建接口文档描述 ID 格式为 `env_<base64 编码字符串>`，其余接口描述为 `env_<ULID>`。建议以实际返回值为准，不要对 ID 内部编码做假设。
- **预热时间**：含 `packages` 的环境创建后需要安装依赖，安装完成前不可被会话绑定。
- **网络策略**：当前仅支持 `unrestricted`，无法限制出站流量。
- **scope 限制**：当前仅支持 `organization`，不支持个人私有作用域。
- **更新 packages 是整体替换**：如果只想新增一个 pip 包，必须先获取当前完整列表再追加后提交，否则原有包会被移除。

## 来源文档

- [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-api)
- [获取 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-get)
- [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-create)
- [列出 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-list)
- [更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-update)
- [删除 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-delete)
- [归档 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-archive)


