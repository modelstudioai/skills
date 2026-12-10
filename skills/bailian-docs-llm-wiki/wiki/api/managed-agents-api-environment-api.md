# managed agents api environment api

Environment（运行环境）定义智能体工具调用的执行沙箱与预装依赖，独立于智能体管理，可被多个会话复用。本文汇总 Environment 的六个 REST 接口（创建、获取、列出、更新、归档、删除）、关键参数与使用约束，便于开发者快速集成。所有接口需先完成 Endpoint 与鉴权配置（Bearer `DASHSCOPE_API_KEY`），详见 [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md) 及其子文档。

## 功能概览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /environments` | 定义沙箱类型、预装依赖与网络策略 |
| 获取 | `GET /environments/{environment_id}` | 返回完整配置 |
| 列出 | `GET /environments` | 分页，按 `created_at` 倒序，默认不含已归档项 |
| 更新 | `POST /environments/{environment_id}` | 部分更新语义 |
| 归档 | `POST /environments/{environment_id}/archive` | 软归档，保留配置 |
| 删除 | `DELETE /environments/{environment_id}` | 硬删除，不可恢复 |

## 关键参数

### 创建请求体

参见 [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md)。

- `name`（string，必填）：工作空间内唯一标识。
- `description`（string，可选）：用途说明。
- `scope`（string，可选）：作用域，目前仅 `organization`（工作空间全部成员可见与复用），默认 `organization`。
- `config.type`（string，可选）：`cloud` 云端容器。**创建后不可修改**；未传 `config` 时服务端默认补全为 `cloud`。
- `config.packages`（object，可选）：预装依赖，按包管理器分组，键为 `apt` / `pip` / `npm`，值为包名数组。安装可能需要预热时间，**完成前环境不可被会话绑定**。
- `config.networking`（object，可选）：网络策略，结构 `{"type": "unrestricted"}`，目前仅支持放行全部出站访问。
- `metadata`（object，可选）：业务自定义键值，不影响运行行为。

### 列表查询参数

- `limit`（int，默认 20，最大 100）：每页数量。
- `page`（string）：首次不传，后续传上一次响应的 `next_page`。
- `include_archived`（bool，默认 false）：是否包含已归档环境。

### Environment 对象主要字段

`id`、`type`（固定 `environment`）、`name`、`description`、`scope`、`config`（含 `type` / `packages` / `networking`）、`metadata`、`archived_at`（未归档为 `null`）、`created_at` / `updated_at`（ISO 8601）。删除接口返回 `type: environment_deleted`，仅含 `id` 与请求标识。

> **注意**：各文档对 ID 格式描述不一致——[创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) 写为 `env_<base64 编码字符串>`，而获取/列出/更新等文档写为 `env_<ULID>`。请以实际返回值为准，不要对 ID 内部编码做假设。

> **注意**：请求标识字段命名不统一——创建与归档文档为 `requestId`（驼峰），获取/列出/更新/删除文档为 `request_id`（下划线）。解析响应时建议兼容两种写法。

## 使用方式

### 创建环境（curl）

```bash
curl -X POST "$AGENTSTUDIO_URL/environments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data-sandbox",
    "scope": "organization",
    "config": {
      "type": "cloud",
      "packages": {"apt": ["ffmpeg"], "pip": ["pandas", "numpy"]},
      "networking": {"type": "unrestricted"}
    }
  }'
```

### SDK 调用（Python）

```python
env = client.environments.create(name="data-sandbox", config={...})
env = client.environments.retrieve("env_xxx")
for e in client.environments.list(include_archived=False, limit=20):
    print(e.id, e.name)
client.environments.update("env_xxx", description="新说明")
client.environments.archive("env_xxx")
client.environments.delete("env_xxx")
```

Java SDK 对应 `client.environments()` 下的 `create` / `retrieve` / `list` / `update` / `archive` / `delete` 方法，列表返回 `CursorPage<Environment>`。

### 更新语义

[更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md) 采用**部分更新**：传入字段被更新，未传字段保留原值。但以下字段为**整体替换**，不做合并：

- `config.packages`：传入即替换全部子键（`apt` / `pip` / `npm`），未列出的包将被移除。
- `config.networking`：传入即整体替换。
- `metadata`：传入即整体替换，不做键级合并。

`config.type` 不可变，传入异于原值将报错。

## 限制和注意事项

- **沙箱类型**：目前仅支持 `cloud` 云端容器，且创建后不可修改。
- **网络策略**：目前仅支持 `unrestricted`（放行全部出站），无细粒度出站控制。
- **依赖预热**：`config.packages` 安装完成前，环境不可被会话绑定；请在绑定前确认就绪。
- **更新与会话快照**：运行中会话使用绑定时的环境快照，不受更新影响；仅新会话使用更新后的配置。
- **归档 vs 删除**：
  - 归档（[归档 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-archive.md)）为软操作，配置保留，默认不出现在列表（除非 `include_archived=true`），仍可 `GET` 查询，已绑定会话继续可用，`archived_at` 被填入归档时间。
  - 删除（[删除 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-delete.md)）为硬删除，配置一并清除且**不可恢复**。需保留配置请改用归档。
- **分页**：列表按 `created_at` 倒序，使用 `next_page` 游标翻页；无更多数据时 `next_page` 不返回或为 `null`。

## 来源文档

- [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-api)
- [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-create)
- [获取 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-get)
- [列出 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-list)
- [删除 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-delete)
- [归档 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-archive)
- [更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-update)


