# managed agents api environment api

Environment（运行环境）定义 Managed Agents 中工具调用的执行沙箱与预装依赖，独立于智能体管理，可被多个会话复用。本文汇总 Environment 资源的六个接口（创建、获取、列出、更新、归档、删除）、Environment 对象的字段语义与部分更新规则，供集成开发时快速查阅。各接口的完整参数与示例见 [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md) 下的子文档。

## 前提

所有接口均需先完成 Endpoint 与鉴权配置（参见 Managed Agents API 总览与认证）。示例中使用环境变量：

- `$AGENTSTUDIO_URL`：服务 Endpoint
- `$DASHSCOPE_API_KEY`：API Key，通过 `Authorization: Bearer` 头传递

## 接口一览

| 操作 | 方法与路径 | 说明 |
| --- | --- | --- |
| 创建 | `POST /environments` | 定义沙箱类型、依赖与网络策略 |
| 获取 | `GET /environments/{environment_id}` | 返回完整配置 |
| 列出 | `GET /environments` | 分页，按 `created_at` 倒序，默认不含归档项 |
| 更新 | `POST /environments/{environment_id}` | 部分更新语义 |
| 归档 | `POST /environments/{environment_id}/archive` | 软归档，配置保留 |
| 删除 | `DELETE /environments/{environment_id}` | 硬删除，不可恢复 |

> **注意**：更新接口使用 `POST /environments/{environment_id}`（而非 `PATCH`/`PUT`），但语义为部分更新，集成时不要按 REST 惯例改写方法。

## Environment 对象与关键参数

### 顶层字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | 环境 ID，形如 `env_xxx` |
| `type` | string | 固定 `environment`；删除接口返回 `environment_deleted` |
| `name` | string | 环境名称，工作空间内唯一 |
| `description` | string | 用途说明 |
| `scope` | string | 作用域，目前为 `organization`（工作空间全部成员可见与复用），创建时默认该值 |
| `config` | object | 运行时配置，见下 |
| `metadata` | object | 业务自定义键值，不影响运行行为 |
| `archived_at` | string \| null | 归档时间，未归档为 `null` |
| `created_at` / `updated_at` | string | ISO 8601 时间 |
| `request_id` | string | 请求唯一标识 |

> **注意**：ID 格式在文档间不一致——[获取 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-get.md)、列出、更新、归档、删除均写作 `env_<ULID>`，而 [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) 写作 `env_<base64 编码字符串>`（示例 `env_N2M2OTc4NTY4ZjRkNDEwZT`）。请勿对 ID 内部编码做解析或校验，按不透明字符串处理。

> **注意**：请求标识字段命名不统一——创建与归档文档的字段表/示例使用 `requestId`，获取、列出、更新、删除使用 `request_id`。做日志埋点时建议兼容两种键名。

### config 子字段

- `config.type`：沙箱类型，目前仅 `cloud`（云端容器）。**创建后不可修改**；创建时未传 `config` 时服务端默认补全为 `cloud`。
- `config.packages`：预装依赖，按包管理器分组，键为 `apt` / `pip` / `npm`，值为包名数组。
  - `apt`：Debian/Ubuntu 包名
  - `pip`：Python 包名
  - `npm`：Node.js 包名
- `config.networking`：网络策略对象，结构 `{"type": "unrestricted"}`，目前仅支持放行全部出站访问。

### 列表查询参数

| 参数 | 类型 | 默认 | 说明 |
| --- | --- | --- | --- |
| `limit` | int | 20 | 每页数量，最大 100 |
| `page` | string | — | 首次不传，后续传上一次响应的 `next_page` |
| `include_archived` | bool | false | 是否包含已归档环境 |

列表响应为 `data`（Environment 数组）+ `next_page`（游标，无更多数据时不返回或为 `null`）+ `request_id`。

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

Python / Java SDK 对应 `client.environments.create(...)` 与 `client.environments().create(EnvironmentCreateParam...)`。

### 获取与分页遍历

```bash
curl "$AGENTSTUDIO_URL/environments/env_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

curl "$AGENTSTUDIO_URL/environments?limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

```python
env = client.environments.retrieve("env_xxx")
for env in client.environments.list(include_archived=False, limit=20):
    print(env.id, env.name)
```

分页需循环取 `next_page` 回填 `page`，直到其为 `null` 或缺失。

### 更新环境（部分更新）

传入字段被更新，未传字段保留原值。详见 [更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md)。

```python
env = client.environments.update(
    "env_xxx",
    description="数据分析沙箱（更新）",
    config={
        "type": "cloud",
        "networking": {"type": "unrestricted"},
        "packages": {"apt": ["ffmpeg"], "pip": ["pandas", "numpy", "scikit-learn"]},
    },
    metadata={"team": "infra"},
)
```

替换规则（易踩坑）：

- `config.type` 不可变，传入异于原值将报错。
- `config.packages` **整体替换**（含 `apt`/`pip`/`npm` 子键），未列出的包会被移除。
- `config.networking`、`metadata` 均为整体替换，`metadata` 不做键级合并。

因此增量加包时，必须先 GET 现有 `packages`，在本地合并后再提交完整对象。

### 归档与删除

```bash
# 软归档：保留配置
curl -X POST "$AGENTSTUDIO_URL/environments/env_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 硬删除：不可恢复
curl -X DELETE "$AGENTSTUDIO_URL/environments/env_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

- 归档返回完整 Environment 对象，`archived_at` 一定非空；归档后默认不出现在列表中（除非 `include_archived=true`），仍可被 GET 查询，已绑定会话继续可用。
- 删除仅返回 `{"id": ..., "type": "environment_deleted", "request_id": ...}`，环境配置一并清除。需保留配置请用归档，参见 [删除 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-delete.md)。

## 限制与注意事项

1. **依赖预热**：`config.packages` 的安装可能需要预热时间，完成前环境不可被会话绑定。创建后应轮询 GET 确认就绪再绑定会话。
2. **快照隔离**：运行中会话使用绑定时的环境快照，环境更新不影响它们；只有新会话使用更新后的配置。
3. **不可变项**：`config.type` 创建后不可修改；`networking.type` 目前仅 `unrestricted`，无法配置出站白名单或禁网。
4. **命名唯一性**：`name` 为工作空间内唯一标识，重复创建会冲突。
5. **作用域**：`scope` 目前仅 `organization`，环境对工作空间全部成员可见与复用，不要在 `metadata` 中存放敏感信息。
6. **删除不可逆**：硬删除无回收站语义，生产环境建议以归档替代删除。
7. **分页上限**：`limit` 最大 100，超出需自行分批。

## 来源文档

- [Environment](../../raw/application-api-reference/managed-agents-api/environment-api.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-api)
- [获取 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-get.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-get)
- [创建 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-create.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-create)
- [列出 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-list.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-list)
- [更新 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-update.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-update)
- [删除 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-delete)
- [归档 Environment](../../raw/application-api-reference/managed-agents-api/environment-api/environment-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/environment-archive)


