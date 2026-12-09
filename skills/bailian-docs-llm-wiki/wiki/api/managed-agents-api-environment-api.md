# managed agents api environment api

Environment API 用于管理百炼 Managed Agents 的运行环境（沙箱），定义工具调用的执行容器与预装依赖。环境独立于智能体，可被多个会话复用；支持创建、查询、更新、归档和删除等全生命周期操作。

## 核心概念

运行环境是工具调用的执行沙箱，当前仅支持 `cloud`（云端容器）类型。每个环境包含：

- **沙箱类型**（`config.type`）：创建后不可变
- **预装依赖**（`config.packages`）：按包管理器分组，支持 `apt`、`pip`、`npm`
- **网络策略**（`config.networking`）：目前仅支持 `unrestricted`（放行全部出站访问）
- **作用域**（`scope`）：默认 `organization`，工作空间全部成员可见与复用

环境与会话的绑定采用**快照机制**——已绑定的运行中会话使用绑定时的环境快照，后续对环境的更新不影响这些会话。详见 [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md)。

## API 端点总览

| 操作 | 方法 | 端点 | 说明 |
|------|------|------|------|
| 创建 | POST | `/environments` | 指定沙箱类型与预装依赖 |
| 获取 | GET | `/environments/{environment_id}` | 返回完整配置 |
| 列出 | GET | `/environments` | 分页列出，默认不含已归档 |
| 更新 | POST | `/environments/{environment_id}` | 部分更新语义 |
| 归档 | POST | `/environments/{environment_id}/archive` | 软归档，已绑定会话仍可用 |
| 删除 | DELETE | `/environments/{environment_id}` | 硬删除，不可恢复 |

所有接口需先完成 Endpoint 与鉴权配置（Bearer Token 方式，使用 `DASHSCOPE_API_KEY`）。

## 关键参数

### 创建请求体

参见 [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md)：

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `name` | string | 是 | 工作空间内唯一标识 |
| `description` | string | 否 | 环境用途说明 |
| `scope` | string | 否 | 默认 `organization` |
| `config.type` | string | 否 | 默认 `cloud`，创建后不可修改 |
| `config.packages` | object | 否 | 键为 `apt`/`pip`/`npm`，值为包名数组 |
| `config.networking` | object | 否 | `{"type": "unrestricted"}` |
| `metadata` | object | 否 | 业务自定义键值，不影响运行行为 |

### 列表查询参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `limit` | int | 20 | 每页数量，最大 100 |
| `page` | string | — | 游标分页，传上一次响应的 `next_page` |
| `include_archived` | bool | false | 是否包含已归档环境 |

### 响应对象结构

```json
{
  "id": "env_xxx",
  "type": "environment",
  "name": "data-sandbox",
  "description": "数据分析沙箱",
  "scope": "organization",
  "config": {
    "type": "cloud",
    "packages": {"apt": ["ffmpeg"], "pip": ["pandas", "numpy"]},
    "networking": {"type": "unrestricted"}
  },
  "metadata": {"team": "infra"},
  "archived_at": null,
  "created_at": "2026-06-16T12:45:34+08:00",
  "updated_at": "2026-06-16T12:45:34+08:00",
  "request_id": "xxx"
}
```

> **注意**：创建和归档接口的响应中请求标识字段名为 `requestId`（驼峰），而获取、列出、更新、删除接口使用 `request_id`（下划线）。开发时请注意区分，避免解析遗漏。

## 使用方式

### 创建环境（curl）

```bash
curl -X POST "$AGENTSTUDIO_URL/environments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data-sandbox",
    "config": {
      "type": "cloud",
      "packages": {"pip": ["pandas", "numpy", "matplotlib"]},
      "networking": {"type": "unrestricted"}
    }
  }'
```

### Python SDK

```python
# 创建
env = client.environments.create(
    name="data-sandbox",
    config={
        "type": "cloud",
        "packages": {"pip": ["pandas", "numpy"]},
        "networking": {"type": "unrestricted"},
    },
)

# 列出
for env in client.environments.list(limit=20):
    print(env.id, env.name)

# 更新
client.environments.update("env_xxx", description="新描述")

# 归档 / 删除
client.environments.archive("env_xxx")
client.environments.delete("env_xxx")
```

### Java SDK

```java
// 创建
Environment env = client.environments().create(
    EnvironmentCreateParam.builder()
        .name("data-sandbox")
        .build());

// 列出
CursorPage<Environment> page = client.environments().list(
    EnvironmentListParam.builder().limit(20).build());

// 归档 / 删除
client.environments().archive("env_xxx");
client.environments().delete("env_xxx");
```

## 更新语义

[更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md) 采用**部分更新**：

- 传入的字段覆盖原值，未传字段保留
- `config.type` **不可变**，传入异于原值将报错
- `config.packages` 传入即**整体替换**（含子键 `apt`、`pip`、`npm`），未列出的包将被移除
- `metadata` 传入即**整体替换**，不做键级合并

这意味着如果只想新增一个 pip 包，必须把已有的全部包一并传入，否则原有包会丢失。

## 生命周期管理

### 归档 vs 删除

| 维度 | 归档 | 删除 |
|------|------|------|
| 操作性质 | 软操作 | 硬操作 |
| 数据保留 | 配置保留，`archived_at` 填入时间 | 配置清除，不可恢复 |
| 列表可见性 | 默认隐藏，`include_archived=true` 可见 | 彻底消失 |
| GET 查询 | 仍可查询 | 不可查询 |
| 已绑定会话 | 继续可用 | — |

建议优先使用归档而非删除，以便保留审计记录和配置回溯能力。

## 限制与注意事项

1. **沙箱类型不可变**：`config.type` 创建后锁定为 `cloud`，无法切换。如需不同类型，须新建环境。
2. **依赖预热**：`config.packages` 中的包安装可能需要预热时间，完成前环境不可被会话绑定。
3. **网络策略受限**：当前仅支持 `unrestricted`（全部出站放行），暂不支持细粒度网络隔离。
4. **名称唯一性**：`name` 在工作空间内必须唯一。
5. **分页上限**：列表接口单页最多返回 100 条记录。
6. **ID 格式**：环境 ID 格式为 `env_<ULID>`（如 `env_N2M2OTc4NTY4ZjRkNDEwZT`）。

> **注意**：创建接口文档中 ID 格式描述为 `env_<base64 编码字符串>`，而其他接口统一描述为 `env_<ULID>`。实际使用时请以服务端返回值为准，不要对 ID 内部编码做假设。

## 来源文档

- [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-api)
- [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-create)
- [获取 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-get)
- [列出 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-list)
- [更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-update)
- [删除 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-delete)
- [归档 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-archive)


