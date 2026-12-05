# model management

百炼平台的模型管理 API 提供对业务空间内模型的查询、限流配额管理和授权控制能力。开发者可通过 HTTP API 或 DashScope SDK 查询可用模型列表及其定价与上下文信息，设置和查询模型级别的请求频率（QPM）与用量（TPM）限流，以及管理模型的推理、微调和部署授权。所有接口均使用 `Authorization: Bearer <API Key>` 认证，支持华北2（北京）、新加坡、日本（东京）等多个地域。

## API 总览

| 操作 | 方法 | 路径 | 说明 |
|------|------|------|------|
| [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) | GET | `/api/v1/models` | 按作者、能力、特性等条件筛选模型，获取定价与上下文长度 |
| [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) | GET | `/api/v1/models/limits` | 查询账号级和业务空间级的 QPM/TPM 及异步任务限制 |
| [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) | POST | `/api/v1/models/limits` | 合并覆盖或删除指定模型的限流配额 |
| [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) | GET | `/api/v1/models/permissions` | 查询可授权或已授权的模型及权限明细 |
| [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) | POST | `/api/v1/models/permissions` | 逐模型授权或一键授权全部推理模型 |

完整接口索引见 [模型管理](../../raw/model-api-reference/model-management.md)。

## 请求地址与认证

各地域 Endpoint 格式为 `https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1/...`，将 `{WorkspaceId}` 替换为业务空间 ID。美国（弗吉尼亚）地域例外，使用 `https://dashscope-us.aliyuncs.com/api/v1/...`。

认证统一在 Header 中设置：

```
Authorization: Bearer <API_KEY>
```

API Key 在百炼控制台对应地域的 API Key 管理页面获取。

## 查询模型列表

### 关键筛选参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `name` | String | 模型名称模糊搜索 |
| `model` | String | 模型 ID 精确查询 |
| `providers` | Array[String] | 按模型作者筛选，如 `qwen`、`deepseek`、`zhipu-ai` |
| `capabilities` | Array[String] | 按能力筛选：`TG`(文本生成)、`Reasoning`(深度思考)、`VU`(视觉理解)、`IG`(图片生成)、`VG`(视频生成)、`ASR`、`TTS` 等 |
| `features` | Array[String] | 按特性筛选：`function-calling`、`structured-outputs`、`web-search`、`cache`、`batch`、`fine-tuning` 等 |
| `context_window` | Integer | 返回上下文长度严格小于该值的模型 |
| `supports` | Array[String] | `inference`(默认) 或 `deploy` |
| `service_site` | String | 部署区域：`global`、`international`、`asia-pacific-china` 等 |

数组参数通过重复参数名传递，如 `capabilities=TG&capabilities=Reasoning`。`capabilities` 和 `features` 仅支持 HTTP API 调用。

### 返回字段要点

每个模型对象包含：
- `model` — 模型 ID，用于推理调用
- `capabilities` / `features` — 支持的能力和特性
- `prices` — 分段计费信息（含输入/输出单价、计费区间）
- `model_info` — 上下文窗口、最大输入/输出 Token 数、最大推理 Token 数
- `inference_metadata` — 输入输出模态（Text / Image / Audio / Video）
- `inference_offline_info` — 预计下线时间（如有）

### 示例

```bash
curl --get "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -d "capabilities=TG" \
    -d "features=function-calling" \
    -d "page_no=1&page_size=20"
```

Python SDK：

```python
import dashscope, os

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1",
)
resp = client.models.list(page_no=1, page_size=20)
print(resp.models, resp.total_count)
```

> **注意**：DashScope Python SDK 2.x 的 `provider` 参数仅在客户端筛选当前页数据，返回的 `total_count` 仍为筛选前总数。如需服务端精确筛选，请使用 HTTP API 的 `providers` 参数。

## 限流管理

### 查询限额

GET `/api/v1/models/limits` 返回两级限流结构：

- **`model_limit`**（账号级）：该模型在当前账号下的总限流上限
- **`workspace_limit`**（业务空间级）：单独为某业务空间设置的限流，所有空间总和不能超过 `model_limit`

每级包含以下字段：

| 字段 | 说明 |
|------|------|
| `request_limit` | 请求频率上限 |
| `request_limit_period` | 周期（秒），`60`=RPM，`1`=QPS |
| `usage_limit` | Token 用量上限，`null` 表示无限制 |
| `usage_limit_field` | 用量类型，如 `total_tokens` |
| `usage_limit_period` | 用量周期（秒） |
| `async_user_queue_limit` | 异步任务排队上限 |
| `async_user_concurrency_limit` | 异步任务最大并发数 |

### 更新限流

POST `/api/v1/models/limits`，Body 中传 `models` 数组（1~200 项），每项指定：

| 字段 | 说明 |
|------|------|
| `model` | 模型 ID（必填） |
| `operation_type` | `OVERLAY`（合并覆盖，默认）或 `DELETE`（删除限流） |
| `request_limit` | QPM 值，非负整数 |
| `request_limit_period` | 周期秒数，通常 `60` |
| `usage_limit` | TPM 值，非负整数 |
| `usage_limit_period` | 周期秒数，通常 `60` |

`OVERLAY` 模式只覆盖传入字段，未传字段保持原值。`DELETE` 模式下限流值字段必须全部为空。

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H "Content-Type: application/json" \
    -d '{"models":[{"model":"qwen-plus","request_limit":60,"request_limit_period":60,"usage_limit":100000,"usage_limit_period":60}]}'
```

**TPM 豁免场景**：若只需限制 RPM 而豁免 TPM，需先 DELETE 清除全部限流，再 OVERLAY 仅设置 QPM。两步非原子操作，中间存在短暂无限制窗口。

> **注意**：不能在没有 QPM 的情况下单独设置 TPM，否则会返回 `InvalidParameter` 错误。必须先设置 QPM 再设置 TPM。

## 授权管理

### 查询授权

GET `/api/v1/models/permissions` 支持以下筛选：

- `authorization_scope`：`AUTHORIZABLE`（可授权，默认）或 `AUTHORIZED`（已授权）
- `action`：权限动作，当前仅支持 `INFERENCE`
- `name` / `model`：模糊/精确搜索

返回每个模型的权限明细：`inference`（推理）、`fine_tune`（微调）、`deploy`（部署），均为 Boolean。

### 更新授权

POST `/api/v1/models/permissions` 支持两种模式：

**逐模型授权**（`access_all_entities` 为 `KEEP` 或不传）：

```json
{
  "models": [
    {"model": "qwen-plus", "inference": true, "finetune": true, "deploy": false},
    {"model": "qwen-max", "inference": true}
  ]
}
```

每项 Boolean 字段：`true`=授权，`false`=取消，不传=保持现状。`models` 数组最多 20 项。

**一键授权**：

```json
{"access_all_entities": "OPEN"}
```

- `OPEN`：授权当前空间全部推理模型（含后续新增模型）
- `CLOSE`：取消一键授权并清空历史推理授权

> **注意**：[更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) 文档中请求参数字段名为 `finetune`，但请求示例中使用了 `fine_tune`；[查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) 返回字段为 `fine_tune`。实际调用时建议以参数表定义的 `finetune` 为准，如遇问题可尝试 `fine_tune`。

## 通用约定

- **分页**：所有查询接口支持 `page_no`（从 1 开始）和 `page_size`（默认 20），通过响应中 `output.total` 判断是否读完。
- **错误处理**：失败时 `success=false`，`code` 和 `message` 字段携带错误信息，`request_id` 用于排查。
- **地域差异**：查询模型列表和查询限额支持多地域 Endpoint；更新限流和授权接口文档中仅列出华北2（北京）地域，其他地域可用性请以实际控制台为准。

## 来源文档

- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) · [官网](https://help.aliyun.com/zh/model-studio/list-models)
- [模型管理](../../raw/model-api-reference/model-management.md) · [官网](https://help.aliyun.com/zh/model-studio/model-management)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) · [官网](https://help.aliyun.com/zh/model-studio/list-quotas)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-rate-limits)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/list-model-permissions)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-permissions)



