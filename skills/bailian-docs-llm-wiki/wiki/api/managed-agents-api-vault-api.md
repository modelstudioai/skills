# managed agents api vault api

Vault（密钥库）是 Managed Agents API 中用于集中存储和管理 Credential 的容器。通过 Vault API，开发者可以对密钥库执行创建、查询、更新、归档与删除等全生命周期操作，实现密钥资源的统一组织与管理。本文汇总各接口的端点、参数与使用方式，供集成开发参考。

## 功能概览

Vault API 提供以下六项核心操作，详见 [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md)：

| 操作 | 方法与端点 | 说明 |
| --- | --- | --- |
| 创建 Vault | `POST /vaults` | 创建密钥库容器 |
| 获取 Vault | `GET /vaults/{vault_id}` | 按 ID 获取单个 Vault 详情 |
| 列出 Vault | `GET /vaults` | 分页列出工作空间下的 Vault，默认不含已归档项 |
| 更新 Vault | `POST /vaults/{vault_id}` | 补丁语义更新名称或元数据 |
| 归档 Vault | `POST /vaults/{vault_id}/archive` | 软归档，已绑定会话不受影响 |
| 删除 Vault | `DELETE /vaults/{vault_id}` | 硬删除，不可恢复，内部全部 Credential 一并删除 |

所有接口调用前需完成 Endpoint 与鉴权配置（Bearer Token 方式使用 `$DASHSCOPE_API_KEY`），请求基址为 `$AGENTSTUDIO_URL`。

## 关键参数

### Vault 对象字段

各接口返回的 Vault 对象结构一致：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | Vault ID，格式 `vlt_xxx` |
| `type` | string | 固定为 `vault`（删除响应为 `vault_deleted`） |
| `display_name` | string | 可读名称，1–255 字符 |
| `metadata` | object | 业务自定义键值对 |
| `archived_at` | string \| null | 归档时间（ISO 8601），未归档时为 `null` |
| `created_at` | string | 创建时间，ISO 8601 |
| `updated_at` | string | 最近更新时间，ISO 8601 |

### 创建与更新

- **创建**（[创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md)）：`display_name` 必填（1–255 字符），`metadata` 可选。
- **更新**（[更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md)）：`display_name` 与 `metadata` 至少提供一个。`metadata` 采用补丁语义——键值设为字符串则追加或覆盖，设为 `null` 则删除该键。

### 列表查询参数

[列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md) 支持以下查询参数：

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `include_archived` | boolean | `false` | 是否包含已归档 Vault |
| `limit` | integer | 20 | 每页数量，最大 100 |
| `page` | string | — | 分页游标，取自上一页响应的 `next_page` |

列表响应包含 `data`（Vault 对象数组）和 `next_page`（下一页游标，无更多数据时为 `null`）。

## 使用方式

### 创建密钥库

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "生产环境密钥箱",
    "metadata": { "environment": "production" }
  }'
```

### 分页遍历（含已归档）

```bash
curl "$AGENTSTUDIO_URL/vaults?include_archived=true&limit=20" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

后续页将上一次响应的 `next_page` 值传入 `page` 参数即可。

### 更新元数据（删除某个键）

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "metadata": { "deprecated_key": null }
  }'
```

### 归档与删除

```bash
# 软归档
curl -X POST "$AGENTSTUDIO_URL/vaults/vlt_xxx/archive" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"

# 硬删除
curl -X DELETE "$AGENTSTUDIO_URL/vaults/vlt_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

删除成功返回 `{ "id": "vlt_xxx", "type": "vault_deleted" }`。

## 限制和注意事项

- **归档 vs 删除**：归档是软操作，仅填入 `archived_at` 并从默认列表中隐藏，已绑定会话仍可继续使用其中的 Credential；删除是硬操作，不可恢复，且会级联删除密钥库内全部 Credential。生产环境建议优先使用归档。
- **命名长度**：`display_name` 限制为 1–255 字符。
- **分页上限**：`limit` 最大 100，超出将触发参数错误。
- **通用错误码**：所有接口均可能返回 `400 InvalidParameter`（参数缺失或非法）和 `401 InvalidApiKey`（API Key 无效），调用方应做好鉴权失败与参数校验的容错处理。

> **注意**：关于删除操作的性质，原始文档存在表述矛盾。[Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md) 总览明确说明删除为"硬删除，不可恢复，密钥库内的全部 Credential 一并删除"，而 [删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md) 子页面开头却写作"软删除指定 Vault，操作不可恢复"。结合"不可恢复"及级联删除 Credential 的行为判断，实际应为**硬删除**，子页面的"软删除"措辞疑为笔误，请以总览描述为准。

## 来源文档

- [Vault](../../raw/application-api-reference/managed-agents-api/vault-api.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-api)
- [创建 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-create.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-create)
- [获取 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-get.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-get)
- [列出 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-list.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-list)
- [更新 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-update.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-update)
- [归档 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-archive.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-archive)
- [删除 Vault](../../raw/application-api-reference/managed-agents-api/vault-api/vault-delete.md) · [官网](https://help.aliyun.com/zh/model-studio/vault-delete)


