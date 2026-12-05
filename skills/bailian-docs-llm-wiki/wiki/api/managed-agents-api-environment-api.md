# managed agents api environment api

Environment（运行环境）定义智能体工具调用的执行沙箱与预装依赖，独立于智能体管理，可被多个会话复用。本文汇总 Environment API 的六个操作端点、关键参数语义与生命周期行为，帮助开发者快速集成环境的创建、查询、更新、归档与删除。调用前需完成 Endpoint 与鉴权配置（Bearer Token 使用 `DASHSCOPE_API_KEY`）。

## 功能概览

| 操作 | 端点 | 说明 |
| --- | --- | --- |
| 创建 | `POST /environments` | 指定沙箱类型与预装依赖 |
| 获取 | `GET /environments/{environment_id}` | 返回完整配置 |
| 列出 | `GET /environments` | 分页列出，按 `created_at` 倒序，默认不含已归档 |
| 更新 | `POST /environments/{environment_id}` | 部分更新语义 |
| 归档 | `POST /environments/{environment_id}/archive` | 软归档，可恢复可见性 |
| 删除 | `DELETE /environments/{environment_id}` | 硬删除，不可恢复 |

各端点的完整请求/响应定义见 [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md)。

## 关键参数

### 创建请求体

- `name`（string，必填）：工作空间内唯一标识。
- `description`（string，可选）：用途说明。
- `scope`（string，可选）：作用域，目前为 `organization`（工作空间全部成员可见与复用），默认 `organization`。
- `config.type`（string，可选）：沙箱类型，目前仅支持 `cloud`（云端容器）。**创建后不可修改**；未传 `config` 时服务端默认补全为 `cloud`。
- `config.packages`（object，可选）：预装依赖，按包管理器分组，键为 `apt` / `pip` / `npm`，值为包名数组。安装可能需要预热时间，**完成前环境不可被会话绑定**。
- `config.networking`（object，可选）：网络策略，结构 `{"type": "unrestricted"}`，目前仅支持放行全部出站访问。
- `metadata`（object，可选）：业务自定义键值，不影响运行行为。

详见 [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md)。

### 列表查询参数

- `limit`（int）：每页数量，默认 20，最大 100。
- `page`（string）：游标分页，首次不传，后续传上一次响应的 `next_page`。
- `include_archived`（bool）：是否包含已归档环境，默认 `false`。

### 响应对象要点

- `id`：环境 ID，格式 `env_<ULID>`。
- `archived_at`：未归档时为 `null`；归档接口返回的对象中一定非空。
- `created_at` / `updated_at`：ISO 8601 时间戳。
- 删除接口返回精简对象：`{id, type: "environment_deleted", request_id}`。

> **注意**：环境 ID 格式在文档间不一致——[创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) 描述为 `env_<base64 编码字符串>`（示例 `env_N2M2OTc4NTY4ZjRkNDEwZT`），而获取/列出/更新/删除等文档均描述为 `env_<ULID>`。请以实际返回值为准，不要对 ID 内部编码做假设。

> **注意**：请求标识字段命名不统一——创建与归档接口的响应字段为 `requestId`（驼峰），获取/列出/更新/删除接口为 `request_id`（下划线）。解析响应时需兼容两种写法。

## 使用方式

创建环境（curl）：

```bash
curl -X POST "$AGENTSTUDIO_URL/environments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data-sandbox",
    "config": {
      "type": "cloud",
      "packages": {"apt": ["ffmpeg"], "pip": ["pandas", "numpy"]},
      "networking": {"type": "unrestricted"}
    }
  }'
```

Python SDK：

```python
env = client.environments.create(
    name="data-sandbox",
    config={"type": "cloud", "packages": {"pip": ["pandas", "numpy"]}},
)

# 分页遍历
for e in client.environments.list(include_archived=False, limit=20):
    print(e.id, e.name)

client.environments.archive("env_xxx")   # 软归档
client.environments.delete("env_xxx")    # 硬删除
```

Java SDK 通过 `client.environments()` 提供对应的 `create` / `retrieve` / `list` / `update` / `archive` / `delete` 方法，列表返回 `CursorPage<Environment>`。

## 更新语义与生命周期

更新采用**部分更新**语义，规则详见 [更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md)：

- 传入的字段被更新，未传字段保留原值。
- `config.type` 不可变，传入异于原值将报错。
- `config.packages`、`config.networking`、`metadata` **传入即整体替换**，不做键级合并——更新 packages 时未列出的包会被移除，务必传完整列表。
- 已绑定该环境的运行中会话使用**绑定时的快照**，不受更新影响；新会话使用更新后的配置。

归档与删除的区别：

- **归档**（软操作）：`archived_at` 填入归档时间，默认不出现在列表中（`include_archived=true` 可显示），仍可被 GET 查询，已绑定会话继续可用。见 [归档 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-archive.md)。
- **删除**（硬操作）：环境配置一并清除，不可恢复。若需保留配置请改用归档。见 [删除 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-delete.md)。

## 限制和注意事项

- 沙箱类型目前仅支持 `cloud`，且创建后不可变更；如需其他类型只能新建环境。
- 网络策略目前仅支持 `unrestricted`（放行全部出站），无法配置受限网络。
- 依赖安装存在预热期，创建后应确认就绪再绑定会话。
- `name` 在工作空间内需唯一，重名创建会失败。
- 列表分页最大 `limit=100`，使用 `next_page` 游标翻页，不要自行拼接页码。
- 更新 packages/metadata 前先 GET 当前值，在其基础上修改后整体提交，避免误删已有配置。

## 来源文档

- [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-api)
- [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-create)
- [获取 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-get)
- [列出 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-list)
- [更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-update)
- [删除 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-delete)
- [归档 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-archive)


