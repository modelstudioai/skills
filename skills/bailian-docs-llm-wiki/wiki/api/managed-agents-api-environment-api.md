# managed agents api environment api

Environment（运行环境）定义智能体工具调用的执行沙箱与预装依赖，独立于智能体管理，可被多个会话复用。本文汇总百炼 Managed Agents API 中 Environment 资源的六个接口（创建、获取、列出、更新、归档、删除）、对象字段与更新语义，供开发者集成时参考。所有接口均需先完成 Endpoint 与鉴权配置（参见各接口文档中的「API 总览与认证」链接）。

## 接口一览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /environments` | 定义沙箱类型、预装依赖与网络策略，返回完整 Environment 对象 |
| 获取 | `GET /environments/{environment_id}` | 按 ID 返回完整配置 |
| 列出 | `GET /environments` | 分页列出工作空间下环境，按 `created_at` 倒序，默认不含已归档项 |
| 更新 | `POST /environments/{environment_id}` | 部分更新语义 |
| 归档 | `POST /environments/{environment_id}/archive` | 软归档，保留配置 |
| 删除 | `DELETE /environments/{environment_id}` | 硬删除，不可恢复 |

资源总览与子接口索引见 [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md)。

## 关键参数

### 请求体（创建 / 更新）

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `name` | string | 创建必填 | 工作空间内唯一标识 |
| `description` | string | 可选 | 环境用途说明 |
| `scope` | string | 可选 | 作用域，目前为 `organization`（工作空间全部成员可见与复用），默认 `organization` |
| `config.type` | string | 可选 | `cloud` 云端容器；**创建后不可修改**。未传 `config` 时服务端默认补全为 `cloud` |
| `config.packages` | object | 可选 | 预装依赖，键为 `apt` / `pip` / `npm`，值为包名数组 |
| `config.networking` | object | 可选 | 网络策略，结构 `{"type": "unrestricted"}`，目前仅支持放行全部出站访问 |
| `metadata` | object | 可选 | 业务自定义键值，不影响运行行为 |

### 查询参数（列出）

- `limit`：int，默认 20，最大 100。
- `page`：string，首次不传，后续传上一次响应的 `next_page`（游标分页）。
- `include_archived`：bool，默认 `false`，是否包含已归档环境。

### Environment 对象字段

`id`、`type`（固定 `environment`）、`name`、`description`、`scope`、`config`（含 `type` / `packages.apt|pip|npm` / `networking.type`）、`metadata`、`archived_at`（未归档为 `null`）、`created_at`、`updated_at`（ISO 8601），以及请求标识字段。删除接口返回的对象 `type` 为 `environment_deleted`，仅含 `id` 与请求标识。

> **注意**：环境 ID 格式在各文档中描述不一致——[创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) 写作 `env_<base64 编码字符串>`（示例 `env_N2M2OTc4NTY4ZjRkNDEwZT`），而获取、列出、更新、归档、删除文档写作 `env_<ULID>`。集成时请将其视为不透明字符串，不要按任一格式做校验或解析。

> **注意**：请求标识字段命名不统一：创建与归档文档为 `requestId`，获取、列出、更新、删除文档为 `request_id`。建议客户端兼容两种键名。

## 使用方式

### 创建环境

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

Python SDK：`client.environments.create(name=..., config={...}, description=..., scope=..., metadata=...)`；Java SDK：`client.environments().create(EnvironmentCreateParam.builder()...build())`。

### 分页遍历

```python
for env in client.environments.list(include_archived=False, limit=20):
    print(env.id, env.name)
```

curl 直接调用 `GET /environments?limit=20`，翻页时把响应中的 `next_page` 作为 `page` 传入；`next_page` 为 `null` 或不返回表示无更多数据。详见 [列出 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-list.md)。

### 更新环境（部分更新）

```python
env = client.environments.update(
    "env_xxx",
    config={
        "type": "cloud",
        "networking": {"type": "unrestricted"},
        "packages": {"apt": ["ffmpeg"], "pip": ["pandas", "numpy", "scikit-learn"]},
    },
    metadata={"team": "infra"},
)
```

语义要点（见 [更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md)）：

- 传入字段被更新，未传字段保留原值。
- `config.type` 不可变，传入异于原值将报错。
- `config.packages`、`config.networking`、`metadata` **传入即整体替换**，不做键级合并；`packages` 中未列出的包会被移除。
- 已绑定该环境的运行中会话使用绑定时的快照，不受更新影响；新会话使用更新后的配置。

### 归档与删除

- 归档：`POST /environments/{id}/archive`，返回完整对象且 `archived_at` 非空。归档后默认不出现在列表中（除非 `include_archived=true`），仍可被 `GET` 查询，已绑定会话继续可用。
- 删除：`DELETE /environments/{id}`，硬删除，配置一并清除且不可恢复。需要保留配置时改用归档，参见 [删除 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-delete.md) 与 [归档 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-archive.md)。

## 限制与注意事项

- **沙箱类型**：当前仅支持 `cloud` 云端容器，且创建后不可变更；如需其他类型只能新建环境。
- **网络策略**：`networking.type` 目前仅支持 `unrestricted`（放行全部出站），无法配置白名单或禁网。
- **依赖预热**：`config.packages` 的安装可能需要预热时间，**完成前环境不可被会话绑定**；创建后应轮询 `GET` 确认就绪再绑定。
- **包管理器范围**：仅支持 `apt`（Debian/Ubuntu）、`pip`（Python）、`npm`（Node.js）三类。
- **命名唯一性**：`name` 在工作空间内唯一，重复创建会冲突。
- **分页上限**：`limit` 最大 100；游标 `page` 不可自行构造。
- **整体替换风险**：更新 `packages` / `metadata` 时务必先 `GET` 取回原值再合并提交，否则会丢失未列出的包或元数据键。
- **归档 vs 删除**：归档可逆性依赖后续接口能力（当前文档未提供取消归档接口），删除为不可恢复操作，生产环境建议优先归档。

## 来源文档

- [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-api)
- [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-create)
- [列出 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-list)
- [获取 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-get)
- [更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-update)
- [删除 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-delete)
- [归档 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-archive)


