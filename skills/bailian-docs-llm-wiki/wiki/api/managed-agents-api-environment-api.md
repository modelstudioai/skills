# managed agents api environment api

Environment API 用于管理智能体工具调用的执行沙箱与预装依赖。环境独立于智能体，可被多个会话复用；支持创建、查询、更新、归档和删除等全生命周期操作。当前仅支持 `cloud`（云端容器）类型沙箱，网络策略仅支持 `unrestricted`（放行全部出站）。

---

## 核心概念

- **环境与会话解耦**：环境定义沙箱配置，会话绑定时获取快照。更新环境不影响已绑定会话，新会话使用最新配置。
- **部分更新语义**：更新接口只修改传入字段，未传字段保留原值。但 `config.packages` 和 `metadata` 为整体替换，不做键级合并。
- **软归档 vs 硬删除**：归档后环境仍可查询、已绑定会话继续可用；删除不可恢复。

详见 [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md)。

---

## API 端点一览

| 操作 | 方法 | 端点 | 说明 |
|------|------|------|------|
| 创建 | POST | `/environments` | 指定沙箱类型与预装依赖 |
| 获取 | GET | `/environments/{environment_id}` | 返回完整配置 |
| 列出 | GET | `/environments` | 分页，默认不含已归档 |
| 更新 | POST | `/environments/{environment_id}` | 部分更新 |
| 归档 | POST | `/environments/{environment_id}/archive` | 软归档 |
| 删除 | DELETE | `/environments/{environment_id}` | 硬删除，不可恢复 |

---

## 关键参数

### 创建请求体

参考 [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md)：

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `name` | string | ✅ | 工作空间内唯一标识 |
| `description` | string | — | 用途说明 |
| `scope` | string | — | 默认 `organization`，工作空间全员可见 |
| `config.type` | string | — | 仅 `cloud`，创建后不可变；未传时服务端默认补全 |
| `config.packages` | object | — | 按包管理器分组：`apt` / `pip` / `npm`，值为包名数组 |
| `config.networking` | object | — | `{"type": "unrestricted"}`，目前仅此选项 |
| `metadata` | object | — | 业务自定义键值，不影响运行行为 |

### 列表查询参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `limit` | int | 20 | 每页数量，最大 100 |
| `page` | string | — | 游标分页，传上次响应的 `next_page` |
| `include_archived` | bool | false | 是否包含已归档环境 |

### 响应对象核心字段

```json
{
  "id": "env_xxx",
  "type": "environment",
  "name": "data-sandbox",
  "config": {
    "type": "cloud",
    "packages": {"apt": ["ffmpeg"], "pip": ["pandas", "numpy"]},
    "networking": {"type": "unrestricted"}
  },
  "metadata": {"team": "infra"},
  "scope": "organization",
  "archived_at": null,
  "created_at": "2026-06-16T12:45:34+08:00",
  "updated_at": "2026-06-16T12:45:34+08:00"
}
```

删除接口响应 `type` 为 `environment_deleted`，仅含 `id` 和请求标识。

---

## 使用示例

### 创建环境（curl）

```bash
curl -X POST "$AGENTSTUDIO_URL/environments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data-sandbox",
    "config": {
      "type": "cloud",
      "packages": {"apt": ["ffmpeg"], "pip": ["pandas", "numpy", "matplotlib"]},
      "networking": {"type": "unrestricted"}
    }
  }'
```

### Python SDK

```python
# 创建
env = client.environments.create(
    name="data-sandbox",
    config={"type": "cloud", "packages": {"pip": ["pandas"]}, "networking": {"type": "unrestricted"}},
)

# 列出
for env in client.environments.list(limit=20):
    print(env.id, env.name)

# 更新（部分更新）
client.environments.update("env_xxx", description="新描述")

# 归档
client.environments.archive("env_xxx")

# 删除
client.environments.delete("env_xxx")
```

---

## 限制与注意事项

1. **`config.type` 不可变**：创建后修改将报错。
2. **`config.packages` 整体替换**：更新时未列出的包会被移除，需传完整列表。参考 [更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md)。
3. **预热时间**：安装包可能需要预热，完成前环境不可被会话绑定。
4. **网络策略受限**：当前仅支持 `unrestricted`，无法限制出站访问。
5. **归档不等于停用**：已绑定会话不受归档影响，仍可正常运行。

> **注意**：不同接口文档中环境 ID 格式描述存在差异——创建接口文档标注为 `env_<base64 编码字符串>`，而获取/更新/删除等接口标注为 `env_<ULID>`。实际使用时以服务端返回值为准，无需自行构造 ID。

> **注意**：创建和归档接口的响应中请求标识字段名为 `requestId`（驼峰），而获取、列出、更新、删除接口为 `request_id`（下划线）。解析响应时需注意兼容两种命名。

## 来源文档

- [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-api)
- [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-create)
- [获取 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-get)
- [列出 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-list)
- [更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-update)
- [删除 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-delete)
- [归档 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-archive)


