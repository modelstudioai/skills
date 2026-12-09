# model management

模型管理是百炼平台提供的一组 REST API，用于查询可用模型清单、管理业务空间级别的限流配额（QPM/TPM）以及控制模型的推理、微调、部署授权。所有接口均基于 HTTP 调用，使用 API Key 进行 Bearer Token 认证，支持多地域 Endpoint。本页汇总各接口的核心参数、调用方式与注意事项，便于开发者快速集成。

## 接口总览

[模型管理](../../raw/model-api-reference/model-management.md) 包含以下五个子接口：

| 接口 | 方法 | 路径 | 用途 |
|------|------|------|------|
| 查询模型列表 | GET | `/api/v1/models` | 获取平台可用模型及定价、上下文长度等元信息 |
| 查询模型限额 | GET | `/api/v1/models/limits` | 查询账号级和业务空间级限流配额 |
| 更新模型限流 | POST | `/api/v1/models/limits` | 设置或删除业务空间下模型的 QPM/TPM |
| 查询模型授权 | GET | `/api/v1/models/permissions` | 查询可授权或已授权的模型权限明细 |
| 更新模型授权 | POST | `/api/v1/models/permissions` | 逐模型授权或一键授权推理/微调/部署 |

## 请求地址与认证

所有接口使用统一的 Endpoint 格式，将 `{WorkspaceId}` 替换为实际业务空间 ID：

```
https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1/...
```

支持的地域包括：华北2（北京 `cn-beijing`）、新加坡（`ap-southeast-1`）、中国香港（`cn-hongkong`）、日本东京（`ap-northeast-1`）、德国法兰克福（`eu-central-1`）。美国弗吉尼亚使用独立域名 `dashscope-us.aliyuncs.com`。

认证方式统一为请求头 `Authorization: Bearer <API_KEY>`，API Key 在百炼控制台对应地域的业务空间中获取。

> **注意**：[更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 和 [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) 的请求示例中使用了 `dashscope.aliyuncs.com` 作为 Endpoint，但请求说明表格中仅列出 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 格式。建议以请求说明中的 WorkspaceId 格式为准，旧域名可能仍兼容但不推荐在新项目中使用。

## 查询模型列表

通过 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) 接口获取平台所有可用模型的详细信息。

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
| `service_site` | String | 部署区域：`global`、`asia-pacific-china`、`international` 等 |

数组参数通过重复参数名传递，如 `capabilities=TG&capabilities=Reasoning`。

### 返回结构要点

每个模型对象包含：
- `model`：模型 ID，用于推理调用时指定模型
- `capabilities` / `features`：能力与特性标签
- `prices`：分段计费信息（含输入/输出单价、计费区间）
- `model_info`：上下文窗口、最大输入/输出 Token 数、最大推理 Token 数
- `inference_metadata`：输入输出模态（Text/Image/Audio/Video）
- `inference_offline_info`：预计下线时间（如有）

分页通过 `page_no` + `page_size` 控制，响应中 `output.total` 为符合条件的总数。

### 调用示例

```bash
curl --get "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -d "capabilities=TG" \
    -d "features=function-calling" \
    -d "page_no=1&page_size=20"
```

Python SDK 用法：

```python
import dashscope, os

client = dashscope.Client(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1",
)
resp = client.models.list(page_no=1, page_size=20)
print(resp.models)        # 当前页模型列表
print(resp.total_count)   # 总数
```

> **注意**：DashScope Python SDK 2.x 的 `provider` 参数仅在客户端对当前页做筛选，`total_count` 仍为筛选前的总数。如需服务端精确筛选，请使用 HTTP API 的 `providers` 参数。

## 限流管理

### 查询限流配额

GET `/api/v1/models/limits` 返回两级限流信息：

- **`model_limit`**（账号级）：该模型在当前账号下的总限流上限
- **`workspace_limit`**（业务空间级）：单独为某业务空间设置的限流，所有空间总和不能超过 `model_limit`

核心字段：

| 字段 | 含义 |
|------|------|
| `request_limit` | 请求频率上限 |
| `request_limit_period` | 周期（秒），`60`=RPM，`1`=QPS |
| `usage_limit` | Token 用量上限，`null` 表示无限制 |
| `usage_limit_field` | 用量类型，如 `total_tokens` |
| `usage_limit_period` | 用量周期（秒） |
| `async_user_queue_limit` | 异步任务排队上限 |
| `async_user_concurrency_limit` | 异步任务最大并发数 |

### 更新限流配额

POST `/api/v1/models/limits`，Body 中传 `models` 数组（1~200 项），每项支持两种操作：

- **`OVERLAY`**（默认）：合并覆盖，只更新传入字段，未传字段保持原值
- **`DELETE`**：删除该模型的全部限流设置，此时限流值字段必须为空

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H "Content-Type: application/json" \
    -d '{
        "models": [{
            "model": "qwen-plus",
            "operation_type": "OVERLAY",
            "request_limit": 60,
            "request_limit_period": 60,
            "usage_limit": 100000,
            "usage_limit_period": 60
        }]
    }'
```

**TPM 豁免场景**：若只需限制 RPM 而不限 TPM，需先 DELETE 全部限流，再 OVERLAY 仅设置 `request_limit`。两步非原子操作，中间存在短暂无限制窗口。

> **注意**：不能在没有 QPM 限制的情况下单独设置 TPM，否则会返回 `InvalidParameter` 错误。必须先设置 `request_limit`，再设置 `usage_limit`。

## 授权管理

### 查询模型授权

GET `/api/v1/models/permissions` 支持以下筛选：

| 参数 | 说明 |
|------|------|
| `authorization_scope` | `AUTHORIZABLE`（可授权，默认）或 `AUTHORIZED`（已授权） |
| `action` | 权限维度，当前仅支持 `INFERENCE` |
| `name` / `model` | 模糊/精确搜索 |

返回每个模型的权限明细对象：`inference`（推理）、`fine_tune`（微调）、`deploy`（部署），值为 Boolean。

### 更新模型授权

POST `/api/v1/models/permissions` 支持两种模式：

**逐模型授权**：`models` 数组（1~20 项），每项指定 `inference`/`finetune`/`deploy` 为 `true`（授权）、`false`（取消）或不传（保持）。

**一键授权**：通过 `access_all_entities` 字段控制：
- `OPEN`：授权当前空间全部推理模型（含后续新增模型）
- `CLOSE`：取消一键授权并清空历史推理授权
- `KEEP`（默认）：保持逐模型授权行为

```bash
# 一键授权所有推理模型
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/permissions" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H "Content-Type: application/json" \
    -d '{"access_all_entities": "OPEN"}'
```

> **注意**：[更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) 的参数表中微调字段名为 `finetune`，但请求示例和 [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) 的返回字段均使用 `fine_tune`（带下划线）。实际调用时建议以 `fine_tune` 为准，或两种写法都测试确认。

## 通用约定与限制

- **分页**：所有 GET 查询接口支持 `page_no`（从 1 开始）和 `page_size`（默认 20），通过 `output.total` 判断是否还有后续页。
- **批量上限**：更新限流单次最多 200 个模型；更新授权逐模型模式单次最多 20 个模型。
- **错误处理**：所有接口返回统一结构 `{code, message, success, output, request_id}`，成功时 `code` 和 `message` 为 `null`。失败时参考 `code` 字段排查，常见错误码如 `InvalidParameter`。
- **地域隔离**：API Key 与业务空间绑定特定地域，跨地域调用需使用对应地域的 Endpoint 和 API Key。

## 来源文档

- [模型管理](../../raw/model-api-reference/model-management.md) · [官网](https://help.aliyun.com/zh/model-studio/model-management)
- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) · [官网](https://help.aliyun.com/zh/model-studio/list-models)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) · [官网](https://help.aliyun.com/zh/model-studio/list-quotas)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-rate-limits)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-permissions)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/list-model-permissions)


