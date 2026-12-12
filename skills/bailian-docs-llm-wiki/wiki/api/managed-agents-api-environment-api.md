# managed agents api environment api

Environment（运行环境）定义智能体工具调用的执行沙箱与预装依赖，独立于智能体管理，可被多个会话复用。本文汇总 Environment API 的六个接口（创建、获取、列出、更新、归档、删除）、Environment 对象字段与更新语义，供集成 Managed Agents 的开发者参考。所有接口需先完成 Endpoint 与鉴权配置（`Authorization: Bearer $DASHSCOPE_API_KEY`，基址 `$AGENTSTUDIO_URL`）。

## 接口一览

| 操作 | 方法与路径 | SDK（Python） |
| --- | --- | --- |
| 创建 | `POST /environments` | `client.environments.create(...)` |
| 获取 | `GET /environments/{environment_id}` | `client.environments.retrieve(id)` |
| 列出 | `GET /environments` | `client.environments.list(...)` |
| 更新 | `POST /environments/{environment_id}` | `client.environments.update(id, ...)` |
| 归档 | `POST /environments/{environment_id}/archive` | `client.environments.archive(id)` |
| 删除 | `DELETE /environments/{environment_id}` | `client.environments.delete(id)` |

接口清单见 [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md)。注意更新使用 `POST` 而非 `PUT/PATCH`。

## Environment 对象与关键参数

### 顶层字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | 环境 ID，前缀 `env_` |
| `type` | string | 固定 `environment`（删除接口返回 `environment_deleted`） |
| `name` | string | 创建时必填，工作空间内唯一标识 |
| `description` | string | 可选，用途说明 |
| `scope` | string | 可选，默认 `organization`：工作空间全部成员可见与复用 |
| `config` | object | 运行时配置，见下 |
| `metadata` | object | 业务自定义键值，不影响运行行为 |
| `archived_at` | string \| null | 归档时间，未归档为 `null` |
| `created_at` / `updated_at` | string | ISO 8601 时间 |

### config 子字段

- `config.type`：目前仅 `cloud`（云端容器）。**创建后不可修改**；创建时未传 `config`，服务端默认补全为 `cloud`。
- `config.packages`：按包管理器分组的预装依赖，键为 `apt`（Debian/Ubuntu）、`pip`（Python）、`npm`（Node.js），值为包名数组。安装可能需要预热时间，**完成前环境不可被会话绑定**。
- `config.networking`：网络策略对象，结构固定为 `{"type": "unrestricted"}`，目前仅支持放行全部出站访问。

字段定义详见 [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md)。

> **注意**：环境 ID 格式在原始文档中描述不一致——创建接口写作 `env_<base64 编码字符串>`（示例 `env_N2M2OTc4NTY4ZjRkNDEwZT`），获取/列出/更新/归档/删除接口写作 `env_<ULID>`。请勿在客户端对 ID 内部编码做任何假设，按不透明字符串处理。

> **注意**：请求唯一标识字段名不统一——创建与归档接口文档为 `requestId`，获取、列出、更新、删除接口为 `request_id`。做日志/链路追踪时建议兼容两种键名。

## 使用方式

### 创建

```bash
curl -X POST "$AGENTSTUDIO_URL/environments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data-sandbox",
    "description": "数据分析沙箱",
    "scope": "organization",
    "metadata": {"team": "infra"},
    "config": {
      "type": "cloud",
      "packages": {"apt": ["ffmpeg"], "pip": ["pandas", "numpy", "matplotlib"]},
      "networking": {"type": "unrestricted"}
    }
  }'
```

响应返回完整 Environment 对象，`archived_at` 为 `null`。

### 列出（游标分页）

查询参数：

- `limit`：int，默认 20，最大 100。
- `page`：string，首次不传，后续传上一次响应的 `next_page`。
- `include_archived`：bool，默认 `false`。

按 `created_at` 倒序返回，默认不含已归档项。响应为 `data`（Environment 数组）+ `next_page`（无更多数据时不返回或为 `null`）+ `request_id`。

```python
for env in client.environments.list(include_archived=False, limit=20):
    print(env.id, env.name)
```

详见 [列出 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-list.md)。

### 获取

`GET /environments/{environment_id}` 返回完整配置（沙箱类型、预装依赖、网络策略）。已归档环境仍可被 GET 查询。

### 更新（部分更新 + 整体替换混合语义）

`POST /environments/{environment_id}`，顶层字段部分更新：传入即更新，未传保留原值。但以下字段为**整体替换**：

- `config.packages`：传入即整体替换（含 `apt`/`pip`/`npm` 子键），未列出的包会被移除。
- `config.networking`：传入即整体替换。
- `metadata`：传入即整体替换，**不做键级合并**。
- `config.type`：不可变，传入异于原值将报错。

会话影响：已绑定该环境的运行中会话使用**绑定时的快照**，不受更新影响；新会话使用更新后的环境。

```python
env = client.environments.update(
    "env_xxx",
    config={
        "type": "cloud",
        "networking": {"type": "unrestricted"},
        "packages": {"apt": ["ffmpeg"], "pip": ["pandas", "numpy", "scikit-learn"]},
    },
)
```

上例中 `matplotlib` 未列出，更新后将被移除。完整语义见 [更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md)。

### 归档与删除

- **归档（软）**：`POST /environments/{id}/archive`。环境保留，`archived_at` 填入归档时间；默认不出现在列表中（除非 `include_archived=true`），仍可 GET；已绑定会话继续可用。响应为完整 Environment 对象。
- **删除（硬）**：`DELETE /environments/{id}`。环境配置一并清除，**不可恢复**。响应仅含 `id`、`type=environment_deleted`、`request_id`。

需要保留配置时用归档替代删除，参见 [归档 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-archive.md) 与 [删除 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-delete.md)。

## 限制与注意事项

1. `config.type` 仅支持 `cloud`，创建后不可变更；`networking.type` 仅支持 `unrestricted`，无法配置出站白名单或禁网。
2. `name` 在工作空间内唯一；`scope` 目前仅 `organization`，即工作空间成员共享可见。
3. 依赖安装存在预热期，创建/更新后需等待就绪才能被会话绑定；建议在绑定前轮询 GET 确认状态。
4. 更新 `packages` / `metadata` / `networking` 时务必提交完整目标值，避免误删已有包或元数据键。
5. 分页为游标式，`limit` 上限 100；不要自行构造 `page` 值，只回传 `next_page`。
6. 归档不等于停用：已绑定会话继续运行，且 GET 仍可访问；只有删除才会清除配置且不可逆。
7. 原始文档未给出取消归档（unarchive）接口，如需恢复列表可见性请确认平台是否提供对应能力，勿依赖未文档化行为。

## 来源文档

- [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-api)
- [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-create)
- [列出 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-list)
- [获取 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-get)
- [更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-update)
- [删除 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-delete)
- [归档 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-archive)


